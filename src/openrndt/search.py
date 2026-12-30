"""Chiamata e parsing di /rest/metadata/search."""

from __future__ import annotations

import re
from datetime import date
from typing import Any, cast
from urllib.parse import quote

from openrndt.client import rndt_request
from openrndt.codelists import (
    DATA_CATEGORIES,
    INSPIRE_CLUSTERS,
    INSPIRE_THEMES,
    INSPIRE_VARIANTS,
)
from openrndt.ipa import ipa_clause
from openrndt.resources import _infer_kind, extract_resources

SEARCH_PATH = "/rest/metadata/search"
MAX_NUM = 5000

# Campo dell'ente responsabile, keyword: `org` ci cerca «contiene» senza
# distinzione di maiuscole (espressione regolare), `org_exact` il valore esatto,
# case-sensitive. È il filtro del plugin openrndt-geolibre. Prima `org` cercava
# la frase su `apiso_OrganizationName_txt`, che contiene anche il contatto di
# chi ha compilato il metadato, e perdeva record (#23: Regione Piemonte 363
# contro 613, verificato live 2026-10-10).
ORG_FIELD = "EnteResponsabile_s"
ORG_EXACT_FIELD = ORG_FIELD

# Link `rel` che NON sono risorse fruibili (rappresentazioni del metadato stesso).
_NON_RESOURCE_RELS = {"alternate", "icon", "self"}
_ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _build_category_clause(values: str) -> str:
    """Traduce una lista di categorie ISO 19115 in clausola Lucene su `keywords_s`.

    Sul RNDT il parametro query string `dataCategory` non filtra: il filtro vero
    è `q=keywords_s:VAL`. Le categorie multiple sono separate da virgola.
    """
    items = [v.strip() for v in values.split(",") if v.strip()]
    if not items:
        return ""
    if len(items) == 1:
        return f"keywords_s:{items[0]}"
    joined = " OR ".join(items)
    return f"keywords_s:({joined})"


def _inspire_theme_codes(values: str | None) -> list[str]:
    """Codici dei temi INSPIRE indicati per codice, nome italiano o inglese."""
    names = {code: code for code in INSPIRE_THEMES}
    for code, theme in INSPIRE_THEMES.items():
        names[theme["it"].lower()] = code
        names[theme["en"].lower()] = code
    for code, variants in INSPIRE_VARIANTS.items():
        names.update({variant.lower(): code for variant in variants})
    codes: list[str] = []
    for value in (values or "").split(","):
        if not value.strip():
            continue
        match = names.get(value.strip().lower())
        if match is None:
            raise ValueError(f"Tema INSPIRE sconosciuto: {value.strip()}. Elenco: discover --what inspire_themes.")
        if match not in codes:
            codes.append(match)
    return codes


def _inspire_cluster_codes(values: str | None) -> list[str]:
    """Codici dei temi dei cluster INSPIRE indicati."""
    codes: list[str] = []
    for value in (values or "").split(","):
        slug = value.strip().lower()
        if not slug:
            continue
        if slug not in INSPIRE_CLUSTERS:
            raise ValueError(f"Cluster INSPIRE sconosciuto: {value.strip()}. Elenco: discover --what inspire_themes.")
        codes += [code for code in INSPIRE_CLUSTERS[slug]["temi"] if code not in codes]
    return codes


def _build_inspire_clause(codes: list[str]) -> str:
    """Clausola su `INSPIRETheme_s` con tutte le forme dei temi indicati.

    Il campo riporta il valore come lo scrive ogni scheda: nome italiano,
    inglese, codice o altre grafie, con distinzione di maiuscole.
    """
    forms: list[str] = []
    for code in codes:
        forms += [INSPIRE_THEMES[code]["it"], INSPIRE_THEMES[code]["en"], code, *INSPIRE_VARIANTS.get(code, ())]
    joined = " OR ".join(f'"{form}"' for form in forms)
    return f"INSPIRETheme_s:({joined})" if forms else ""


def _normalize_bbox_crs(bbox_crs: str | None) -> str | None:
    if bbox_crs is None:
        return None
    norm = bbox_crs.strip().upper().replace(":", "")
    if norm in {"EPSG4326", "CRS84", "WGS84"}:
        return "EPSG:4326"
    raise ValueError(
        "`bbox_crs` non supportato: usare EPSG:4326 (alias accettati: CRS:84, WGS84)."
    )


def _validate_bbox(bbox: str) -> None:
    """Verifica la forma di `bbox` prima di interrogare l'API.

    Serve perché il RNDT ignora in silenzio una bbox malformata e risponde con
    l'intero catalogo: `bbox="non,valido"` e `bbox="12,45,11"` restituivano
    23.738 record con exit code 0, cioè un falso successo per chi controlla solo
    il numero di risultati. Una bbox invertita fa invece rispondere 500.
    """
    parts = [p.strip() for p in bbox.split(",")]
    if len(parts) != 4:
        raise ValueError(f"`bbox` richiede quattro valori xmin,ymin,xmax,ymax (ricevuti {len(parts)}: {bbox!r}).")
    try:
        xmin, ymin, xmax, ymax = (float(p) for p in parts)
    except ValueError:
        raise ValueError(f"`bbox` accetta solo numeri: {bbox!r}.") from None
    for name, value in (("xmin", xmin), ("xmax", xmax)):
        if not -180 <= value <= 180:
            raise ValueError(f"`bbox`: {name}={value} fuori dall'intervallo delle longitudini (-180..180).")
    for name, value in (("ymin", ymin), ("ymax", ymax)):
        if not -90 <= value <= 90:
            raise ValueError(f"`bbox`: {name}={value} fuori dall'intervallo delle latitudini (-90..90).")
    if xmin >= xmax:
        raise ValueError(f"`bbox`: xmin ({xmin}) deve essere minore di xmax ({xmax}).")
    if ymin >= ymax:
        raise ValueError(f"`bbox`: ymin ({ymin}) deve essere minore di ymax ({ymax}).")


def _validate_iso_date(value: str, *, param_name: str) -> None:
    if not _ISO_DATE_RE.match(value):
        raise ValueError(f"`{param_name}` deve essere nel formato yyyy-mm-dd.")
    try:
        date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"`{param_name}` non è una data di calendario valida.") from exc


def _build_date_range_clause(field: str, start: str | None, end: str | None, *, label: str) -> str | None:
    if start is None and end is None:
        return None
    if start is not None:
        _validate_iso_date(start, param_name=f"{label}_from")
    if end is not None:
        _validate_iso_date(end, param_name=f"{label}_to")
    lower = f"{start}T00:00:00Z" if start is not None else "*"
    upper = f"{end}T23:59:59Z" if end is not None else "*"
    return f"{field}:[{lower} TO {upper}]"


def _escape_phrase(value: str) -> str:
    """Prepara un valore per una clausola Lucene tra virgolette."""
    return value.replace("\\", "\\\\").replace('"', '\\"')


# Caratteri speciali Lucene da escapare nel testo libero; `*` e `?` restano
# utilizzabili come wildcard (comportamento mutuato dal plugin geolibre).
_Q_LUCENE_SPECIAL = re.compile(r"[+\-&|!(){}\[\]^\"~:\\\/]")


def _escape_term(word: str) -> str:
    """Escapa i caratteri speciali Lucene di una singola parola, tenendo `*` e `?`."""
    return _Q_LUCENE_SPECIAL.sub(lambda c: f"\\{c.group(0)}", word)


def _looks_like_lucene(q: str) -> bool:
    """Vero se `q` contiene già sintassi Lucene (campo:valore, frasi, booleani).

    Gli operatori booleani contano solo in maiuscolo e come parola a sé, come
    in Lucene: `catasto AND siciliana` passa intatta, `e`/`o` restano parole.
    Anche `-termine`/`+termine` a inizio parola (esclusione/obbligo) passano
    intatti; il trattino dentro una parola (`Emilia-Romagna`) no. Così pure
    fuzzy e boost attaccati a una parola (`catasto~1`, `catasto^2`).
    """
    return bool(re.search(r'[:"()]|\b(?:AND|OR|NOT)\b|(?:^|\s)[+-]\S|\S[~^]', q))


_Q_MODES = ("all", "any", "lucene")


def _check_q_mode(mode: str) -> None:
    if mode not in _Q_MODES:
        raise ValueError(f"`q_mode` non valido: {mode!r} (usare 'all', 'any' o 'lucene').")


def _build_text_clause(q: str, mode: str) -> str:
    """Costruisce la clausola testo per `q` secondo la modalità richiesta.

    ``all`` (default): le parole sono unite in AND — il motore RNDT con la
    query "nuda" usa l'OR e una query multi-parola comune ("copertura del
    suolo") matcha l'intero catalogo (~24k record, verificato live).
    ``any``: parole in OR. ``lucene``: pass-through per chi scrive la sintassi.
    In ``all``/``any`` una `q` che contiene già sintassi Lucene (`:`, virgolette,
    parentesi) passa intatta, per retrocompatibilità con ``keywords_s:VAL``.
    Sempre in ``all``/``any`` le parole senza lettere né cifre (il " - " di un
    titolo incollato, `–`, `/`) sono scartate: in AND azzererebbero la ricerca.
    """
    _check_q_mode(mode)
    text = q.strip()
    if not text:
        raise ValueError("`q` non può essere vuoto o di soli spazi.")
    if mode == "lucene" or _looks_like_lucene(text):
        return f"({text})"
    words = [_escape_term(w) for w in text.split() if any(c.isalnum() for c in w)]
    if not words:
        raise ValueError("`q` non contiene parole: solo spazi o segni di punteggiatura.")
    joiner = " AND " if mode == "all" else " OR "
    return "(" + joiner.join(words) + ")"


# Caratteri speciali dell'espressione regolare Lucene, come nel plugin
# (`REGEX_SPECIAL` in `src/rndt/query.ts`).
_REGEX_SPECIAL = set('.?+*|{}[]()"\\#@&<>~/')


def _contains_ignore_case(value: str) -> str:
    """Espressione regolare Lucene che trova `value` ovunque, senza distinzione di maiuscole.

    Ogni lettera diventa la classe `[xX]`, i caratteri speciali sono escapati:
    porting di `containsIgnoreCase` del plugin openrndt-geolibre, così CLI e
    plugin trovano gli stessi record.
    """
    parts = []
    for c in value.strip():
        lower, upper = c.lower(), c.upper()
        if lower != upper and len(lower) == len(upper) == 1:
            parts.append(f"[{lower}{upper}]")
        else:
            parts.append(f"\\{c}" if c in _REGEX_SPECIAL else c)
    return "/.*" + "".join(parts) + ".*/"


def _build_org_clause(org: str | None, org_exact: str | None) -> str | None:
    """Clausola Lucene per la ricerca per ente, sull'ente responsabile (``EnteResponsabile_s``).

    ``org`` cerca il nome ovunque nel valore, senza distinzione di maiuscole
    (``regione piemonte`` trova anche «Regione Piemonte - A1601B - …»).
    ``org_exact`` confronta il valore esatto, case-sensitive, utile quando si
    conosce già la stringa memorizzata in catalogo.
    """
    if org is not None and org_exact is not None:
        raise ValueError("Usa `org` oppure `org_exact`, non entrambi.")
    if org is not None:
        value = org.strip()
        if not value:
            raise ValueError("`org` non può essere vuoto.")
        return f"{ORG_FIELD}:{_contains_ignore_case(value)}"
    if org_exact is not None:
        value = org_exact.strip()
        if not value:
            raise ValueError("`org_exact` non può essere vuoto.")
        return f'{ORG_EXACT_FIELD}:"{_escape_phrase(value)}"'
    return None


def search(
    *,
    q: str | None = None,
    q_mode: str = "all",
    bbox: str | None = None,
    bbox_crs: str | None = None,
    org: str | None = None,
    org_exact: str | None = None,
    ipa: str | None = None,
    data_category: str | None = None,
    inspire_theme: str | None = None,
    inspire_cluster: str | None = None,
    open_data: bool = False,
    time: str | None = None,
    modified: str | None = None,
    updated_from: str | None = None,
    updated_to: str | None = None,
    published_from: str | None = None,
    published_to: str | None = None,
    sort: str | None = None,
    start: int = 1,
    num: int = 10,
    fmt: str = "json",
    item_id: str | None = None,
) -> dict[str, Any] | str:
    """Esegue una ricerca su /rest/metadata/search.

    Ritorna un dict (parsed JSON) se `fmt` è `json` o `json-source`,
    altrimenti la stringa con il body grezzo (XML, CSV, KML, …). Nel dict ogni
    risultato riceve in più la chiave ``geolibre_url`` (vedi :func:`geolibre_url`);
    il resto è la risposta dell'API invariata.

    ``org`` e ``org_exact`` (mutuamente esclusivi) filtrano sull'ente
    responsabile ``EnteResponsabile_s``: il primo cerca il testo ovunque nel
    valore, senza distinzione di maiuscole, il secondo il valore esatto.
    Entrambi si combinano in AND con gli altri filtri.

    ``ipa`` filtra sul codice IPA dell'ente titolare, il prefisso dell'id, senza
    distinzione di maiuscole: uno o più codici separati da virgola, in OR
    (vedi :func:`openrndt.ipa.ipa_clause`). Si combina in AND con ``org``.

    ``inspire_theme`` (codici o nomi, separati da virgola, in OR) e
    ``inspire_cluster`` (slug dei cluster) filtrano sui temi INSPIRE in tutte le
    forme presenti nel catalogo (:func:`openrndt.codelists.inspire_tree` ha
    l'elenco). Il tema esiste solo su dataset e serie: i servizi restano fuori.

    ``open_data`` tiene solo le schede dichiarate open data: ``isOpendata`` non
    vuoto, la regola indicata da AgID nella pagina delle API (2026-11-06) e la
    stessa di ``open`` nei risultati compatti (:func:`record_license`).

    Nota su `sort` (verificato live): l'ordinamento reale usa la sintassi
    `campo:asc|desc` su un campo sortable (keyword `_s`, data `_dt`, intero `_i`),
    es. ``sort="apiso_Modified_dt:desc"``. I valori ``dateDescending`` /
    ``dateAscending``, documentati fino al 31/07/2026, NON ordinano (vengono ignorati).
    Non esiste un campo data-di-pubblicazione ordinabile: il proxy più affidabile
    per "ultimi pubblicati" è ``apiso_Modified_dt``.

    Solleva ``ValueError`` su parametri non validi e ``httpx.HTTPError`` (incluse
    ``httpx.HTTPStatusError`` per le risposte 4xx/5xx e ``httpx.ConnectError`` /
    ``httpx.TimeoutException`` per i problemi di rete) se la richiesta fallisce.
    Con ``fmt`` JSON, una risposta con body non-JSON valido (pur status 2xx)
    solleva ``json.JSONDecodeError`` (sottoclasse di ``ValueError``).
    """
    if num > MAX_NUM:
        raise ValueError(f"`num` non può superare {MAX_NUM} (richiesto: {num}).")
    if start < 1:
        raise ValueError("`start` deve essere ≥ 1.")
    if bbox_crs is not None and bbox is None:
        raise ValueError("`bbox_crs` richiede anche `bbox`.")
    if bbox is not None:
        _validate_bbox(bbox)
        _normalize_bbox_crs(bbox_crs)
    if modified is not None and (updated_from is not None or updated_to is not None):
        raise ValueError("Usa `modified` oppure `updated_from/updated_to`, non entrambi.")

    _check_q_mode(q_mode)
    params: dict[str, Any] = {"f": fmt, "start": start, "num": num}
    non_q_clauses: list[str] = []
    org_clause = _build_org_clause(org, org_exact)
    if org_clause:
        non_q_clauses.append(org_clause)
    if ipa is not None:
        non_q_clauses.append(ipa_clause(ipa))
    if data_category:
        clause = _build_category_clause(data_category)
        if clause:
            non_q_clauses.append(clause)
    for codes in (_inspire_theme_codes(inspire_theme), _inspire_cluster_codes(inspire_cluster)):
        if codes:
            non_q_clauses.append(_build_inspire_clause(codes))
    if open_data:
        non_q_clauses.append("_exists_:isOpendata")
    updated_clause =_build_date_range_clause("apiso_Modified_dt", updated_from, updated_to, label="updated")
    if updated_clause:
        non_q_clauses.append(updated_clause)
    published_clause = _build_date_range_clause(
        "apiso_PublicationDate_dt", published_from, published_to, label="published"
    )
    if published_clause:
        non_q_clauses.append(published_clause)
    q_parts: list[str] = []
    if q:
        q_parts.append(_build_text_clause(q, q_mode))
    q_parts.extend(non_q_clauses)
    if q_parts:
        params["q"] = " AND ".join(q_parts) if len(q_parts) > 1 else q_parts[0]
    if bbox:
        params["bbox"] = bbox
    if time:
        params["time"] = time
    if modified:
        params["modified"] = modified
    if sort:
        params["sort"] = sort
    if item_id:
        params["id"] = item_id

    response = rndt_request(SEARCH_PATH, params=params)
    if item_id and response.status_code == 404:
        # `id=` vuole l'`_id` del catalogo: un fileid diverso (schede AGEA) dà
        # 404. Si risale all'`_id` dal fileid, come fa il plugin (#67).
        from openrndt.item import AmbiguousItemIdError, ItemNotFoundError

        ids = catalog_ids_for_fileid(item_id)
        if not ids:
            raise ItemNotFoundError(item_id)
        if len(ids) > 1:
            raise AmbiguousItemIdError(item_id, ids)
        params["id"] = ids[0]
        response = rndt_request(SEARCH_PATH, params=params)
    response.raise_for_status()
    if fmt in {"json", "json-source"}:
        data: dict[str, Any] = response.json()
        # payload non oggetto: lo segnala il chiamante (es. la CLI), qui non si tocca
        results = data.get("results") if isinstance(data, dict) else None
        if isinstance(results, list):
            for result in results:
                if isinstance(result, dict):
                    result["geolibre_url"] = geolibre_url(result.get("id"))
        return data
    return response.text


def catalog_ids_for_fileid(fileid: str) -> list[str]:
    """``_id`` del catalogo delle schede il cui ``fileid`` è ``fileid``.

    Di solito coincidono, ma non sempre: le ortofoto AGEA hanno ``_id``
    ``agea:OI:DATEVOLO:m001+-++-+2026-09-25+12:42:55`` e fileid
    ``agea:OI:ORTOIMMAGINI:m004``. L'endpoint item e ``search(item_id=…)``
    vogliono l'``_id``. Lista vuota se nessuna scheda ha quel fileid.
    """
    response = rndt_request(
        SEARCH_PATH, params={"f": "json", "start": 1, "num": 5, "q": f'fileid:"{_escape_phrase(fileid)}"'}
    )
    response.raise_for_status()
    results = response.json().get("results") or []
    return [str(r["id"]) for r in results if isinstance(r, dict) and r.get("id")]


def _resource_types(links: list[dict[str, Any]]) -> list[str]:
    """Tipi di risorsa fruibile (WMS/WFS/download/…) dedotti dai `links`.

    Esclude le rappresentazioni del metadato (rel alternate/icon/self) e tiene i
    `dctype` valorizzati; un `rel=enclosure` senza dctype è un download diretto.
    """
    types: set[str] = set()
    for link in links:
        if link.get("rel") in _NON_RESOURCE_RELS:
            continue
        dctype = link.get("dctype")
        href = link.get("href")
        if isinstance(href, str) and _infer_kind(href) == "WMTS":
            # come `extract_resources`: l'URL che dice WMTS vince sul dctype (AGEA: "ImageServer")
            types.add("WMTS")
        elif dctype:
            types.add(dctype)
        elif link.get("rel") == "enclosure":
            types.add("download")
    return sorted(types)


def _topic_category(source: dict[str, Any], categories: list[dict[str, Any]]) -> str | None:
    """Categoria ISO 19115 del record.

    Preferisce `apiso_TopicCategory_s` (campo canonico); in mancanza, cerca una
    categoria ISO nota sia tra le `keywords_s` sia tra i `categories` del record.
    """
    topic = source.get("apiso_TopicCategory_s")
    if isinstance(topic, list):
        topic = topic[0] if topic else None
    if topic:
        return cast(str, topic)
    keywords = source.get("keywords_s")
    if isinstance(keywords, str):
        keywords = [keywords]
    candidates = list(keywords or []) + [c.get("term") for c in categories]
    return next((k for k in candidates if k in DATA_CATEGORIES), None)


def record_dates(result: dict[str, Any]) -> tuple[str | None, str | None]:
    """Date di un risultato: ``(updated, indexed)``.

    ``updated`` è la data della scheda di metadato (``apiso_Modified_dt``): è la
    stessa su cui filtrano ``updated_from``/``updated_to`` ed è l'unico campo
    data valorizzato su tutto il catalogo. ``indexed`` è l'istante in cui il
    record è stato indicizzato dal catalogo (``sys_modified_dt``, esposto
    dall'API come campo top-level ``updated``): non dice nulla né sul dato né
    sulla scheda, e varia a blocchi con le reindicizzazioni.
    """
    source = result.get("_source") or {}
    updated = source.get("apiso_Modified_dt")
    if isinstance(updated, list):
        updated = updated[0] if updated else None
    indexed = source.get("sys_modified_dt") or result.get("updated")
    # I valori arrivano da JSON non tipizzato: verificarli invece di asserirli
    # con un cast, così un campo di forma inattesa diventa None e non un tipo
    # sbagliato che si propaga silenziosamente negli output.
    return (
        updated if isinstance(updated, str) else None,
        indexed if isinstance(indexed, str) else None,
    )


# Valori di `isOpendata` che dichiarano soltanto "questo è un open data" senza
# nominare una licenza. Vanno tolti perché altrimenti il campo `license` degli
# output riporterebbe il marcatore al posto della licenza.
_OPENDATA_MARKERS = {"opendata", "open data"}

# Campi dei vincoli in cui molte schede dichiarano la licenza (blocco INSPIRE
# `useConstraints`/`otherConstraints`) quando `isOpendata` è vuoto.
_CONSTRAINT_FIELDS = ("apiso_OtherConstraints_s", "apiso_AccessConstraints_s")
# Segnali che un valore nomina una licenza. Volutamente stretto: gli stessi
# campi contengono soprattutto frasi sull'accesso («Nessuna limitazione al
# pubblico accesso», «Dato pubblico»), che non sono licenze, e URL di pagine
# di condizioni d'uso restrittive. Misurato il 2026-11-02 su 6.944 schede con
# `apiso_OtherConstraints_s` e senza `isOpendata`: 3.105 ne danno una licenza.
_LICENSE_RE = re.compile(
    r"creativecommons\.org/(licenses|publicdomain)"
    r"|publications\.europa\.eu/resource/authority/licen[cs]e/"
    r"|creative ?commons"
    r"|\bcc[- ]?(by|0)\b|\bccby\b"
    r"|\biodl\b|\bodbl\b|opendatacommons\.org|italian open data licen",
    re.IGNORECASE,
)


def _strings(raw: Any) -> list[str]:
    """Valori stringa non vuoti e senza spazi ai bordi, da un campo lista o scalare."""
    values = raw if isinstance(raw, list) else [raw] if raw is not None else []
    return [v.strip() for v in values if isinstance(v, str) and v.strip()]


def record_license(source: dict[str, Any]) -> tuple[bool, str | None]:
    """Licenza dichiarata da un record: ``(open, license)``.

    ``open`` è vero quando ``isOpendata`` è presente e non vuoto, cioè quando la
    scheda si dichiara open data secondo la definizione di RNDT. ``license``
    sono i valori dello stesso campo diversi dal marcatore; se non ce ne sono,
    i valori di ``apiso_OtherConstraints_s`` e ``apiso_AccessConstraints_s`` che
    nominano una licenza (URL Creative Commons, URI delle licenze EU, sigle
    CC BY/CC0, IODL, ODbL). In entrambi i casi uniti da ``; `` e riportati
    **come sono**: il RNDT non li normalizza e convivono ``CC BY 4.0``,
    ``CCBY``, URL e interi paragrafi di disclaimer. ``None`` se non se ne trova.

    Il ripiego non tocca ``open``: una scheda può avere ``open=False`` e una
    licenza aperta, come le ortofoto AGEA o il DUSAF lombardo, che la
    dichiarano solo nel blocco INSPIRE delle condizioni d'uso. ``open`` resta
    allineato a RNDT finché AgID non chiarisce come ricava ``isOpendata`` (#28).

    Misurato su 3000 record (2026-08-29): ``isOpendata`` è presente sul 72%, ma
    1177 di quei record sono dell'Agenzia delle Entrate e senza di essi la
    copertura scende al 55%; in un terzo dei casi contiene il solo marcatore.
    """
    texts = _strings(source.get("isOpendata"))
    is_open = bool(texts)
    named = [v for v in texts if v.lower() not in _OPENDATA_MARKERS]
    if not named:
        candidates = [v for field in _CONSTRAINT_FIELDS for v in _strings(source.get(field))]
        named = list(dict.fromkeys(v for v in candidates if _LICENSE_RE.search(v)))
    return (is_open, "; ".join(named) if named else None)


# GeoLibre web con il plugin openrndt-geolibre: `?rndt=<id>` apre il record nel
# pannello (plugin >= 0.1.6), `?plugin=` installa il plugin a chi non ce l'ha.
# GeoLibre Desktop 3.2.0 non legge ancora `?plugin=` per i plugin del registro.
GEOLIBRE_WEB_URL = "https://web.geolibre.app/"
GEOLIBRE_PLUGIN = "openrndt-geolibre"


def geolibre_url(item_id: Any, layers: list[tuple[str, str]] | None = None) -> str | None:
    """Indirizzo che apre il record in GeoLibre web, nel plugin openrndt-geolibre.

    L'id è codificato per l'URL (contiene `:`). ``None`` senza id.
    ``layers``: coppie ``(tipo, nome)`` con tipo ``wms``, ``wmts`` o ``arcgis``,
    dal basso verso l'alto; ognuna diventa un ``rndtLayer=<id>~<tipo>~<nome>`` e
    il plugin aggiunge il layer dal primo servizio della scheda che lo elenca
    (``wms`` e ``arcgis`` dalla 0.3.5, ``wmts`` dalla 0.5.0). L'id è l'``_id`` del
    catalogo: il ``+`` delle schede AGEA diventa ``%2B``.
    """
    if not isinstance(item_id, str) or not item_id:
        return None
    url = f"{GEOLIBRE_WEB_URL}?plugin={GEOLIBRE_PLUGIN}&rndt={quote(item_id, safe='')}"
    for kind, name in layers or []:
        url += f"&rndtLayer={quote(f'{item_id}~{kind}~{name}', safe='')}"
    return url


# `--sort` della CLI → `rndtSort` del plugin (`SORTS` in `src/rndt/url-params.ts`).
_GEOLIBRE_SORTS = {
    "title:asc": "title",
    "title:desc": "title-desc",
    "apiso_Modified_dt:desc": "newest",
    "apiso_Modified_dt:asc": "oldest",
}


def results_bbox(payload: dict[str, Any]) -> list[float] | None:
    """Riquadro ``[ovest, sud, est, nord]`` che contiene i ``bbox`` dei risultati.

    ``None`` se nessun risultato ha un bbox numerico. Un solo record nazionale
    porta il riquadro all'Italia intera. Un bbox con gli estremi invertiti è
    raddrizzato: le 35 schede AVEPA hanno ovest maggiore di est (2026-10-10).
    """
    boxes: list[list[float]] = []
    for r in payload.get("results", []) or []:
        b = r.get("bbox") or {}
        values = [b.get(k) for k in ("xmin", "ymin", "xmax", "ymax")]
        numbers = [float(v) for v in values if isinstance(v, (int, float)) and not isinstance(v, bool)]
        if len(numbers) == 4:
            xmin, ymin, xmax, ymax = numbers
            boxes.append([min(xmin, xmax), min(ymin, ymax), max(xmin, xmax), max(ymin, ymax)])
    if not boxes:
        return None
    return [min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)]


def geolibre_search_url(
    *,
    q: str | None = None,
    q_mode: str = "all",
    bbox: str | None = None,
    bbox_crs: str | None = None,
    org: str | None = None,
    org_exact: str | None = None,
    ipa: str | None = None,
    data_category: str | None = None,
    inspire_theme: str | None = None,
    inspire_cluster: str | None = None,
    open_data: bool = False,
    time: str | None = None,
    modified: str | None = None,
    updated_from: str | None = None,
    updated_to: str | None = None,
    published_from: str | None = None,
    published_to: str | None = None,
    sort: str | None = None,
    item_id: str | None = None,
    view: list[float] | None = None,
) -> dict[str, Any]:
    """Indirizzo che apre in GeoLibre web, nel plugin openrndt-geolibre, la stessa ricerca di :func:`search`.

    Ritorna ``{"url", "untranslated", "notes"}``: ``untranslated`` sono i nomi
    dei filtri che il plugin non ha (il link li ignora), ``notes`` le
    differenze da sapere su quelli tradotti. ``view`` (``[ovest, sud, est,
    nord]``, vedi :func:`results_bbox`) diventa ``rndtView`` solo senza
    ``bbox``: la mappa si apre sull'area dei risultati senza filtrarli.
    ``bbox_crs`` accetta solo alias di WGS84, quindi ``bbox`` passa così com'è.
    Parametri del plugin dalla 0.3.11 (#27, #40, #42).
    """
    _check_q_mode(q_mode)
    filters = {
        "q": q, "bbox": bbox, "org": org, "org_exact": org_exact, "ipa": ipa, "data_category": data_category,
        "inspire_theme": inspire_theme, "inspire_cluster": inspire_cluster, "open_data": open_data or None, "time": time, "modified": modified, "updated_from": updated_from, "updated_to": updated_to,
        "published_from": published_from, "published_to": published_to, "sort": sort,
    }
    if item_id:
        # Con l'id il plugin apre quella scheda: gli altri filtri non contano.
        others = [name for name, value in filters.items() if value is not None]
        return {"url": geolibre_url(item_id), "untranslated": others, "notes": []}
    params: list[tuple[str, str]] = []
    untranslated: list[str] = []
    notes: list[str] = []
    if q is not None and q.strip():
        params.append(("rndt", q.strip()))
        if q_mode == "lucene" or (q_mode == "all" and _looks_like_lucene(q.strip())):
            params.append(("rndtMode", "lucene"))
        elif q_mode == "any":
            params.append(("rndtMode", "lucene" if _looks_like_lucene(q.strip()) else "any"))
    if bbox is not None:
        params.append(("rndtBbox", ",".join(v.strip() for v in bbox.split(","))))
    elif view is not None:
        params.append(("rndtView", ",".join(f"{v:g}" for v in view)))
    ente = org if org is not None else org_exact
    if ente is not None and ente.strip():
        # Il plugin legge la virgola come elenco di enti; tra virgolette il nome resta uno (dalla 0.3.9, #40).
        params.append(("rndtOrg", f'"{ente.strip()}"' if "," in ente else ente.strip()))
        if org_exact is not None:
            notes.append("org_exact: nel plugin l'ente è un «contiene» senza distinzione di maiuscole, può trovare anche varianti del nome")
    if ipa is not None and ipa.strip():
        # `rndtIpa` dal plugin 0.3.11, stessa clausola di `--ipa` (#42).
        params.append(("rndtIpa", ",".join(v.strip() for v in ipa.split(",") if v.strip())))
    if data_category is not None and data_category.strip():
        params.append(("rndtKeywords", ",".join(v.strip() for v in data_category.split(",") if v.strip())))
    theme_codes = _inspire_theme_codes(inspire_theme)
    if len(theme_codes) == 1:
        # `rndtTheme` accetta un solo tema; dal plugin 0.5.3 ne cerca tutte le forme.
        params.append(("rndtTheme", theme_codes[0]))
    elif theme_codes:
        untranslated.append("inspire_theme")
    if _inspire_cluster_codes(inspire_cluster):
        untranslated.append("inspire_cluster")
    if open_data:
        params.append(("rndtOpen", "1"))
    if updated_from is not None or updated_to is not None:
        params.append(("rndtDate", "modified"))
        params += [(k, v) for k, v in (("rndtFrom", updated_from), ("rndtTo", updated_to)) if v is not None]
        untranslated += [n for n in ("published_from", "published_to") if filters[n] is not None]
    elif published_from is not None or published_to is not None:
        params.append(("rndtDate", "publication"))
        params += [(k, v) for k, v in (("rndtFrom", published_from), ("rndtTo", published_to)) if v is not None]
    if sort is not None:
        if sort in _GEOLIBRE_SORTS:
            params.append(("rndtSort", _GEOLIBRE_SORTS[sort]))
        else:
            untranslated.append("sort")
    untranslated += [n for n in ("time", "modified") if filters[n] is not None]
    if bbox_crs is not None and bbox is None:
        untranslated.append("bbox_crs")
    query = "".join(f"&{k}={quote(v, safe=',')}" for k, v in params)
    return {
        "url": f"{GEOLIBRE_WEB_URL}?plugin={GEOLIBRE_PLUGIN}{query}",
        "untranslated": untranslated,
        "notes": notes,
    }


def record_url(result: dict[str, Any]) -> str | None:
    """Permalink della scheda sul portale, dai link del record.

    È il link ``rel="alternate"`` di tipo ``text/html``, cioè la pagina pubblica
    citabile del metadato (presente su 200 record su 200 in un campione del
    2026-08-29). ``None`` se il record non lo espone.
    """
    for link in result.get("links") or []:
        if not isinstance(link, dict):
            continue
        if link.get("rel") == "alternate" and link.get("type") == "text/html":
            href = link.get("href")
            if isinstance(href, str) and href:
                return href
    return None


def _first_str(value: Any) -> str | None:
    """Primo valore stringa non vuoto di un campo che arriva scalare o array."""
    if isinstance(value, list):
        value = next((v for v in value if isinstance(v, str) and v), None)
    return value if isinstance(value, str) and value else None


def record_org(source: dict[str, Any]) -> str | None:
    """Ente del record: il responsabile (``EnteResponsabile_s``), e solo se manca ``apiso_OrganizationName_txt``.

    ``apiso_OrganizationName_txt`` contiene anche il contatto di chi ha
    compilato il metadato: per molte schede della Regione Piemonte è «CSI
    Piemonte». È lo stesso ente su cui filtra ``org`` (#23).
    """
    return _first_str(source.get(ORG_FIELD)) or _first_str(source.get("apiso_OrganizationName_txt"))


def contact_point(source: dict[str, Any]) -> dict[str, str | None]:
    """Punto di contatto designato del dataset: nome, email e sito web."""
    return {
        "name": _first_str(source.get("PuntoDiContatto_s")),
        "email": _first_str(source.get("PuntoDiContattoEmail_s")),
        "website": _first_str(source.get("PuntoDiContattoSitoWeb_s")),
    }


def download_urls(source: dict[str, Any]) -> list[str]:
    """URL di download dichiarati: ``url_download_s`` + ``url_http_download_s``.

    I due campi arrivano con tipi incoerenti (scalare o array) a seconda della
    scheda: la normalizzazione in lista mantiene l'ordine dei campi e scarta i
    valori non stringa. I contenuti non vengono giudicati: il RNDT mette qui
    anche URL che non sono download diretti (verificato: un GetCapabilities
    WMS dentro ``url_http_download_s``).
    """
    urls: list[str] = []
    for field in ("url_download_s", "url_http_download_s"):
        value = source.get(field)
        if isinstance(value, list):
            urls.extend(u for u in value if isinstance(u, str) and u)
        elif isinstance(value, str) and value:
            urls.append(value)
    return urls


def bbox_from_envelope(envelope: Any) -> dict[str, float] | None:
    """bbox ``{xmin,ymin,xmax,ymax}`` dall'``envelope_geo`` Elasticsearch.

    L'envelope ha coordinate ``[[xmin, ymax], [xmax, ymin]]`` (angolo nord-ovest
    e sud-est). ``None`` se assente o malformato: nessuna bbox inventata.
    """
    try:
        coords = envelope[0]["coordinates"]
        (xmin, ymax), (xmax, ymin) = coords
        return {"xmin": xmin, "ymin": ymin, "xmax": xmax, "ymax": ymax}
    except (IndexError, KeyError, TypeError, ValueError):
        return None


# Path del permalink pubblico della scheda: lo stesso che il server mette nei
# link `alternate` delle risposte di ricerca (verificato sul portale ufficiale).
# L'endpoint `item` non espone quei link, per cui il permalink va costruito
# dall'id. È fisso e non segue `OPENRNDT_BASE_URL`: il portale e l'API stanno su
# path diversi, e per un mirror non esiste un permalink da dedurre.
CATALOG_PERMALINK = "https://geodati.gov.it/geoportal-catalog/rest/metadata/item"


def item_record(payload: dict[str, Any]) -> dict[str, Any]:
    """Documento normalizzato di ``get``: vocabolario di ``search`` + dettaglio.

    Espande la busta Elasticsearch in un oggetto con gli stessi campi delle
    risposte di ricerca (``id``, ``title``, ``org``, ``category``, e le date
    ``updated``/``indexed`` con la stessa semantica di ``compact``), più i
    dettagli utili alla scheda: ``data_date`` (del dato, non della scheda),
    ``contact`` (nome/email/sito del punto di contatto designato), ``bbox``
    (da ``envelope_geo``), ``lineage``, ``resources`` (come ``resources``
    senza check), ``url`` (permalink citabile) e ``geolibre_url`` (il record
    aperto in GeoLibre web). ``_source`` e i flag della
    busta sono preservati inalterati per chi li usa già.
    """
    source = payload.get("_source") or {}
    updated, indexed = record_dates(payload)
    is_open, license_text = record_license(source)
    item_id = _first_str(source.get("fileid")) or payload.get("_id")
    record: dict[str, Any] = {
        "id": item_id,
        "title": _first_str(source.get("title")),
        "description": _first_str(source.get("description")),
        "org": record_org(source),
        "type": _first_str(source.get("apiso_Type_s")),
        "category": _topic_category(source, []),
        "updated": updated,
        "indexed": indexed,
        "data_date": (
            _first_str(source.get("apiso_RevisionDate_dt"))
            or _first_str(source.get("apiso_CreationDate_dt"))
            or _first_str(source.get("apiso_PublicationDate_dt"))
        ),
        "open": is_open,
        "license": license_text,
        "contact": contact_point(source),
        "bbox": bbox_from_envelope(source.get("envelope_geo")),
        "lineage": _first_str(source.get("apiso_Lineage_txt")),
        "resources": extract_resources(payload),
        "url": (
            f"{CATALOG_PERMALINK}/{quote(str(item_id), safe='')}/html"
            if item_id
            else None
        ),
        # Il plugin apre la scheda dall'`_id` del catalogo, che può differire dal fileid.
        "geolibre_url": geolibre_url(payload.get("_id") or item_id),
    }
    for key in ("_index", "_id", "_version", "_seq_no", "_primary_term", "found", "_source"):
        if key in payload:
            record[key] = payload[key]
    return record


def compact_results(payload: dict[str, Any]) -> list[dict[str, Any]]:
    """Riduce la risposta di :func:`search` a record sintetici per agenti/pipe.

    Una voce per risultato con i soli campi ad alto segnale: ``id``, ``title``,
    ``org`` (ente responsabile, vedi :func:`record_org`; altrimenti
    ``author.name``), ``type``, ``category`` (ISO 19115), ``updated`` (data
    della scheda), ``indexed`` (indicizzazione nel catalogo),
    ``open`` e ``license`` (vedi :func:`record_license`), ``url`` (permalink della scheda),
    ``geolibre_url`` (il record aperto in GeoLibre web, vedi :func:`geolibre_url`)
    e ``resources`` (tipi di servizio/download fruibili), ``email`` (punto di contatto
    designato, vedi :func:`contact_point`) e ``download`` (URL dichiarati, vedi
    :func:`download_urls`). Pensata per l'output ``--format compact`` (NDJSON), ma
    utilizzabile direttamente come libreria.
    """
    records: list[dict[str, Any]] = []
    for r in payload.get("results", []) or []:
        source = r.get("_source") or {}
        categories = r.get("categories") or []
        org = record_org(source) or (r.get("author") or {}).get("name")
        updated, indexed = record_dates(r)
        is_open, license_text = record_license(source)
        records.append(
            {
                "id": r.get("id"),
                "title": r.get("title"),
                "org": org,
                "type": source.get("apiso_Type_s"),
                "category": _topic_category(source, categories),
                "updated": updated,
                "indexed": indexed,
                "open": is_open,
                "license": license_text,
                "url": record_url(r),
                "geolibre_url": geolibre_url(r.get("id")),
                "resources": _resource_types(r.get("links") or []),
                "email": _first_str(source.get("PuntoDiContattoEmail_s")),
                "download": download_urls(source),
            }
        )
    return records


def organization_names(payload: dict[str, Any]) -> list[str]:
    """Nomi di ente distinti presenti nei risultati, in ordine di frequenza.

    L'API RNDT ignora il parametro ``facet``: l'unico modo per scoprire come un
    ente è scritto in catalogo è aggregare a valle un campione di risultati.
    """
    counts: dict[str, int] = {}
    for r in payload.get("results", []) or []:
        source = r.get("_source") or {}
        for field in (ORG_EXACT_FIELD, "apiso_OrganizationName_txt"):
            value = source.get(field)
            if isinstance(value, str) and value.strip():
                counts[value] = counts.get(value, 0) + 1
                break
    return [name for name, _ in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))]
