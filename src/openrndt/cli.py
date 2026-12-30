"""CLI Typer di openrndt."""

from __future__ import annotations

import json
import shlex
from typing import Any, NoReturn, cast

import httpx
import typer

from openrndt import codelists, config, output
from openrndt._version import __version__
from openrndt.ipa import (
    find_ipa,
    find_ipa_registry,
    ipa_vocabulary,
    ipa_vocabulary_date,
)
from openrndt.item import (
    AmbiguousItemIdError,
    ItemNotFoundError,
    get_item,
    get_item_html,
    get_item_xml,
    resolve_item_id,
)
from openrndt.resources import (
    PROBE_LIMIT,
    check_resources,
    extract_resources,
    geolibre_map_url,
    list_layers,
)
from openrndt.search import (
    ORG_EXACT_FIELD,
    compact_results,
    geolibre_search_url,
    geolibre_url,
    item_record,
    organization_names,
    record_dates,
    record_license,
    record_org,
    record_url,
    results_bbox,
)
from openrndt.search import search as do_search

app = typer.Typer(
    help=(
        "openrndt — CLI per il Repertorio Nazionale dei Dati Territoriali.\n\n"
        "Variabili d'ambiente:\n"
        f"  {config.ENV_BASE_URL}   Override del base URL "
        f"(default: {config.DEFAULT_BASE_URL}).\n"
    ),
    no_args_is_help=True,
    add_completion=False,
)


def _version_callback(value: bool) -> bool:
    if value:
        typer.echo(f"openrndt {__version__}")
        raise typer.Exit(0)
    # Click usa il valore di ritorno del callback come valore dell'opzione:
    # restituire None renderebbe `version` None invece che False.
    return value


@app.callback()
def _root(
    version: bool = typer.Option(
        False,
        "--version",
        "-V",
        help="Stampa la versione di openrndt ed esce.",
        callback=_version_callback,
        is_eager=True,
    ),
    base_url: str | None = typer.Option(
        None,
        "--base-url",
        help=f"Override del base URL RNDT (default: env {config.ENV_BASE_URL} o {config.DEFAULT_BASE_URL}).",
    ),
    timeout: float | None = typer.Option(
        None,
        "--timeout",
        help=f"Timeout HTTP in secondi per singolo tentativo (default: {config.DEFAULT_TIMEOUT}). "
        "Con i retry su timeout/5xx (3 tentativi), il caso peggiore è ~3x questo valore.",
    ),
    fmt: str | None = typer.Option(
        None,
        "--format",
        "-F",
        help=(
            "Formato di output: json (default), table (per search una riga per scheda, con l'id intero), csv, "
            "compact (NDJSON per agenti, solo per search). "
            "Se omesso, `search --profile` passa automaticamente a table."
        ),
        case_sensitive=False,
    ),
) -> None:
    config.set_base_url(base_url)
    config.set_timeout(timeout)
    if fmt is None:
        output.set_mode("json", explicit=False)
    else:
        try:
            output.set_mode(fmt.lower())
        except ValueError as exc:
            typer.echo(str(exc), err=True)
            raise typer.Exit(2)


def _http_error(exc: httpx.HTTPError, *, sort: str | None = None) -> NoReturn:
    """Stampa un messaggio leggibile su stderr ed esce 1 — mai uno stack trace.

    Distingue una risposta HTTP di errore (status) da un problema di rete
    (connessione rifiutata, timeout dopo i retry, DNS): in entrambi i casi
    l'agente che orchestra la CLI deve capire l'esito dal solo output.
    """
    if isinstance(exc, httpx.HTTPStatusError):
        typer.echo(f"Errore HTTP {exc.response.status_code}: {exc.request.url}", err=True)
        if sort:
            typer.echo(
                "Se l'errore riguarda --sort: su RNDT ordinano solo `title` e "
                "`apiso_Modified_dt` (forma campo:asc|desc); `dateAscending`, "
                "`dateDescending` sono ignorati, `relevance` è l'ordine predefinito. "
                "Vedi `discover --what sort_values`.",
                err=True,
            )
    else:
        url = getattr(getattr(exc, "request", None), "url", None) or config.get_base_url()
        typer.echo(
            f"Errore di rete: impossibile contattare {url} ({type(exc).__name__}).",
            err=True,
        )
    raise typer.Exit(1)


_RAW_DATE_NOTE = (
    "Nota sulle date: nel JSON grezzo dell'API il campo top-level `updated` è "
    "l'istante di indicizzazione nel catalogo (`_source.sys_modified_dt`), non la "
    "data della scheda. La data della scheda — quella su cui filtrano "
    "--updated-from/--updated-to — è `_source.apiso_Modified_dt`. Negli output "
    "table/csv/compact i due campi si chiamano `updated` e `indexed`."
)


def _table_date_caption(row: dict[str, Any]) -> str | None:
    """Legenda sotto la tabella: quale data è quale."""
    if "updated" not in row:
        return None
    caption = "updated = data della scheda (apiso_Modified_dt)"
    if "indexed" in row:
        caption += " · indexed = indicizzazione nel catalogo"
    return caption


def _uses_date_filters(sort: str | None, *filters: str | None) -> bool:
    """True se la ricerca usa un filtro data o un ordinamento su un campo data.

    I campi data del RNDT hanno tutti suffisso ``_dt``: riconoscerli così copre
    anche ``sys_modified_dt`` (ordinamento per indicizzazione), che è proprio il
    caso in cui la nota serve di più.
    """
    sorts_by_date = sort is not None and "_dt" in sort.lower()
    return sorts_by_date or any(v is not None for v in filters)


def _total_count(payload: dict[str, Any]) -> int:
    """Conteggio totale dalla risposta, gestendo il tipo variabile di `total`."""
    total = payload.get("total")
    if isinstance(total, dict):
        return int(total.get("value", 0) or 0)
    return int(total or 0)


_ORG_STOPWORDS = {"di", "del", "della", "dei", "delle", "dell", "de", "la", "il", "lo", "e", "d"}


def _org_probe_token(value: str) -> str | None:
    """Token più distintivo di un nome di ente, per la ricerca esplorativa."""
    tokens = [t.strip("'\"()") for t in value.replace("'", " ").split()]
    candidates = [t for t in tokens if len(t) >= 4 and t.lower() not in _ORG_STOPWORDS]
    if not candidates:
        return None
    return max(candidates, key=len)


def _cli_prefix() -> str:
    """`openrndt`, con `--base-url` se si interroga un catalogo diverso da quello di default."""
    base = config.get_base_url()
    return "openrndt" if base == config.DEFAULT_BASE_URL else f"openrndt --base-url {shlex.quote(base)}"


def _link_warnings(link: dict[str, Any]) -> None:
    """Su stderr i filtri che il link GeoLibre non porta e le differenze da sapere."""
    if link["untranslated"]:
        names = ("open" if name == "open_data" else name for name in link["untranslated"])
        flags = ", ".join("--" + name.replace("_", "-") for name in names)
        typer.echo(f"Non applicati nel link (il plugin non li ha): {flags}", err=True)
    for note in link["notes"]:
        typer.echo(f"Nota sul link: {note}", err=True)


def _contact_clause(value: str) -> str:
    """Frase su `apiso_OrganizationName_txt`, il campo con contatti e sigle (case-insensitive)."""
    phrase = value.strip().replace("\\", "\\\\").replace('"', '\\"')
    return f'apiso_OrganizationName_txt:"{phrase}"'


def _contact_count(org: str) -> int:
    """Schede in cui `org` compare fra gli enti citati nel metadato, se non è in nessun ente responsabile.

    Un ente che compila o distribuisce metadati per altri (CSI Piemonte per la
    Regione) non è mai ente responsabile: `--org` lo trova a zero, ma lì c'è.
    Zero quando `--org` da solo trova qualcosa: lo zero viene da un altro filtro.
    """
    try:
        if _total_count(cast(dict[str, Any], do_search(org=org, num=1, fmt="json"))):
            return 0
        payload = do_search(q=_contact_clause(org), q_mode="lucene", num=1, fmt="json")
    except (httpx.HTTPError, ValueError):
        return 0
    return _total_count(payload) if isinstance(payload, dict) else 0


def _suggest_orgs(org: str) -> list[str]:
    """Nomi di ente in catalogo che assomigliano a `org` (una sola chiamata).

    L'API ignora `facet`: l'unico modo di scoprire come un ente è scritto in
    catalogo è aggregare a valle un campione di risultati sul token più
    distintivo del nome cercato.

    La ricerca esplorativa usa la frase su `apiso_OrganizationName_txt`, non il
    filtro di `--org`: lì ci sono anche le sigle (`arpae`, `csi`), mentre
    l'ente responsabile è scritto per esteso. I nomi proposti sono quelli
    dell'ente responsabile (:func:`organization_names`), quindi rilanciabili
    con `--org` (#23).
    """
    token = _org_probe_token(org)
    if token is None:
        return []
    try:
        payload = do_search(q=_contact_clause(token), q_mode="lucene", num=200, fmt="json")
    except (httpx.HTTPError, ValueError):
        return []
    if not isinstance(payload, dict):
        return []
    # Solo i record con un ente responsabile: il nome del contatto, rilanciato
    # con `--org`, non troverebbe nulla.
    with_owner = [
        r for r in payload.get("results", []) or [] if ((r.get("_source") or {}).get(ORG_EXACT_FIELD) or "").strip()
    ]
    return organization_names({"results": with_owner})[:8]


def _no_results_hint(
    q: str | None,
    bbox: str | None,
    data_category: str | None,
    time: str | None,
    org: str | None = None,
    org_exact: str | None = None,
    inspire: bool = False,
    open_data: bool = False,
) -> None:
    """Avviso su stderr per ricerca senza risultati, con suggerimenti contestuali."""
    hints: list[str] = []
    if org_exact:
        hints.append(
            f"--org-exact è un confronto esatto e case-sensitive su {ORG_EXACT_FIELD}: "
            "prova --org, che cerca il nome ovunque senza distinzione di maiuscole"
        )
    if org:
        suggestions = _suggest_orgs(org)
        exact = next((s for s in suggestions if s.lower() == org.strip().lower()), None)
        contacts = 0 if exact is not None else _contact_count(org)
        if exact is not None:
            hints.append(
                f"l'ente '{exact}' esiste in catalogo: a dare zero è un altro filtro, "
                "rimuovili uno alla volta"
            )
        elif suggestions:
            hints.append("enti simili presenti in catalogo: " + " | ".join(suggestions))
        codes = find_ipa(org) if exact is None else []
        if codes:
            hints.append(
                "codici IPA nel vocabolario: "
                + " | ".join(f"--ipa {c['codice']} ({c['nome_ipa'] or (c['enti'][0] if c['enti'] else c['codice'])}, {c['schede']} schede)" for c in codes[:3])
            )
        registry = find_ipa_registry(org) if exact is None and not codes else []
        if registry:
            more = f" e altri {len(registry) - 3}: {_cli_prefix()} discover --what ipa --match {shlex.quote(org.strip())}" if len(registry) > 3 else ""
            hints.append(
                "nell'Indice PA ma senza schede nel RNDT: "
                + " | ".join(f"{c['codice']} ({c['nome_ipa']})" for c in registry[:3])
                + more
            )
        if contacts:
            hints.append(
                f"'{org.strip()}' non è nel nome di nessun ente responsabile, ma in tutto il "
                f"catalogo compare in {contacts} schede fra gli enti citati nel metadato "
                "(chi lo compila o distribuisce, o una sigla): "
                + _cli_prefix()
                + " search --q "
                + shlex.quote(_contact_clause(org))
            )
        elif exact is None and not suggestions:
            hints.append(
                f"nessun ente in catalogo somiglia a '{org}': l'ente potrebbe non "
                "pubblicare sul RNDT (i suoi dati possono essere pubblicati da un "
                "ente sovraordinato). Cerca per territorio con --bbox e "
                "AmbitoTerritoriale_s:Locale"
            )
    if q:
        if ":" in q:
            hints.append(
                "allarga o semplifica il testo di --q (campo:valore richiede il valore "
                "esatto; per i campi _s è case-sensitive)"
            )
        else:
            hints.append(f'allarga il testo di --q o usa wildcard (es. --q "*{q}*")')
    if data_category:
        hints.append("rimuovi --data-category")
    if inspire:
        hints.append("rimuovi il filtro sul tema INSPIRE: il tema esiste solo su dataset e serie, mai sui servizi")
    if open_data:
        hints.append("rimuovi --open: molti enti non dichiarano la licenza nel campo degli open data")
    if time:
        hints.append("allarga o rimuovi --time (il periodo può non avere record)")
    if bbox:
        hints.append(
            "allarga o rimuovi --bbox (il filtro è per sovrapposizione; "
            "molti record dichiarano bbox nazionali)"
        )
    if q and ":" not in q:
        hints.append(
            "se cercavi un ente: usa --org (ente responsabile che contiene il testo, "
            "case-insensitive), oppure cerca per territorio con --bbox e "
            "AmbitoTerritoriale_s:Locale"
        )
    typer.echo("Nessun risultato per la ricerca.", err=True)
    if hints:
        typer.echo("Suggerimenti: " + " ; ".join(hints), err=True)


def _result_rows(payload: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for r in payload.get("results", []) or []:
        bbox = r.get("bbox") or {}
        source = r.get("_source") or {}
        updated, _indexed = record_dates(r)
        is_open, license_text = record_license(source)
        rows.append(
            {
                "id": r.get("id"),
                "title": r.get("title"),
                "updated": updated,
                "org": record_org(source),
                "author": (r.get("author") or {}).get("name"),
                "open": is_open,
                "license": license_text,
                "url": record_url(r),
                "geolibre_url": geolibre_url(r.get("id")),
                "bbox": (
                    f"{bbox.get('xmin')},{bbox.get('ymin')},{bbox.get('xmax')},{bbox.get('ymax')}"
                    if bbox
                    else None
                ),
            }
        )
    return rows


def _bbox_text(bbox: dict[str, Any]) -> str | None:
    xmin = bbox.get("xmin")
    ymin = bbox.get("ymin")
    xmax = bbox.get("xmax")
    ymax = bbox.get("ymax")
    if not all(isinstance(v, (int, float)) for v in (xmin, ymin, xmax, ymax)):
        return None
    return f"{xmin},{ymin},{xmax},{ymax}"


def _gis_result_rows(payload: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    records_by_id = {
        r.get("id"): r for r in (payload.get("results", []) or []) if isinstance(r, dict) and r.get("id") is not None
    }
    for compact in compact_results(payload):
        record = records_by_id.get(compact.get("id"), {})
        bbox = record.get("bbox") or {}
        rows.append(
            {
                "id": compact.get("id"),
                "title": compact.get("title"),
                "type": compact.get("type"),
                "category": compact.get("category"),
                "org": compact.get("org"),
                "updated": compact.get("updated"),
                "indexed": compact.get("indexed"),
                "open": compact.get("open"),
                "license": compact.get("license"),
                "url": compact.get("url"),
                "geolibre_url": compact.get("geolibre_url"),
                "resources": ",".join(compact.get("resources") or []),
                "bbox": _bbox_text(bbox),
            }
        )
    return rows


def _resource_url_map(result: dict[str, Any]) -> dict[str, str]:
    resources: dict[str, str] = {}
    for link in (result.get("links") or []):
        if not isinstance(link, dict):
            continue
        href = link.get("href")
        dctype = link.get("dctype")
        if not isinstance(href, str) or not isinstance(dctype, str) or not dctype:
            continue
        key = dctype.upper()
        if key not in resources:
            resources[key] = href
    return resources


def _qgis_result_rows(payload: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    records_by_id = {
        r.get("id"): r for r in (payload.get("results", []) or []) if isinstance(r, dict) and r.get("id") is not None
    }
    for compact in compact_results(payload):
        record = records_by_id.get(compact.get("id"), {})
        bbox = record.get("bbox") or {}
        links = _resource_url_map(record)
        rows.append(
            {
                "id": compact.get("id"),
                "title": compact.get("title"),
                "type": compact.get("type"),
                "category": compact.get("category"),
                "org": compact.get("org"),
                "updated": compact.get("updated"),
                "indexed": compact.get("indexed"),
                "open": compact.get("open"),
                "license": compact.get("license"),
                "url": compact.get("url"),
                "geolibre_url": compact.get("geolibre_url"),
                "wms_url": links.get("WMS"),
                "wfs_url": links.get("WFS"),
                "download_url": links.get("DOWNLOAD"),
                "xmin": bbox.get("xmin"),
                "ymin": bbox.get("ymin"),
                "xmax": bbox.get("xmax"),
                "ymax": bbox.get("ymax"),
            }
        )
    return rows


_TABLE_LICENSE_MAX = 60


def _rows_for_table(rows: list[dict[str, Any]], *, preset: bool = False) -> list[dict[str, Any]]:
    """Adatta le righe alla lettura a terminale.

    Solo per `--format table`: `url` e `geolibre_url` escono (un indirizzo
    lungo rende illeggibile la tabella), `open` diventa sì/no e `license` viene troncata, perché il
    campo del RNDT contiene spesso interi paragrafi di disclaimer. In `csv`,
    `compact` e `footprints` i valori restano interi. Senza i profili `gis` e
    `qgis` (``preset``) escono anche `author` e `bbox`, e la data perde l'ora:
    così ogni scheda sta su una riga (#61).
    """
    hidden = {"url", "geolibre_url"} if preset else {"url", "geolibre_url", "author", "bbox"}
    adapted: list[dict[str, Any]] = []
    for row in rows:
        new_row = {k: v for k, v in row.items() if k not in hidden}
        if not preset and isinstance(new_row.get("updated"), str):
            new_row["updated"] = new_row["updated"][:10]
        if isinstance(new_row.get("open"), bool):
            new_row["open"] = "sì" if new_row["open"] else "no"
        license_text = new_row.get("license")
        if isinstance(license_text, str) and len(license_text) > _TABLE_LICENSE_MAX:
            new_row["license"] = license_text[: _TABLE_LICENSE_MAX - 1] + "…"
        adapted.append(new_row)
    return adapted


def _bbox_feature(result: dict[str, Any]) -> dict[str, Any] | None:
    bbox = result.get("bbox") or {}
    xmin = bbox.get("xmin")
    ymin = bbox.get("ymin")
    xmax = bbox.get("xmax")
    ymax = bbox.get("ymax")
    if not all(isinstance(v, (int, float)) for v in (xmin, ymin, xmax, ymax)):
        return None
    source = result.get("_source") or {}
    updated, indexed = record_dates(result)
    is_open, license_text = record_license(source)
    compact = {
        "id": result.get("id"),
        "title": result.get("title"),
        "org": record_org(source) or (result.get("author") or {}).get("name"),
        "type": source.get("apiso_Type_s"),
        "updated": updated,
        "indexed": indexed,
        "open": is_open,
        "license": license_text,
        "url": record_url(result),
        "geolibre_url": geolibre_url(result.get("id")),
        "resources": sorted(_resource_url_map(result).keys()),
    }
    return {
        "type": "Feature",
        "geometry": {
            "type": "Polygon",
            "coordinates": [
                [
                    [xmin, ymin],
                    [xmax, ymin],
                    [xmax, ymax],
                    [xmin, ymax],
                    [xmin, ymin],
                ]
            ],
        },
        "properties": compact,
    }


def _q_mode_option() -> Any:
    return typer.Option(
        "all",
        "--q-mode",
        help="Modalità del testo di --q: 'all' (default, parole in AND), 'any' (OR), "
        "'lucene' (sintassi passata intatta). Una q con sintassi Lucene (`:`, "
        "virgolette, parentesi, AND/OR/NOT, -/+ a inizio parola, termine~1, "
        "termine^2) passa intatta "
        "qualunque sia la modalità.",
    )


@app.command()
def search(
    q: str | None = typer.Option(
        None,
        "--q",
        "-q",
        help="Testo di ricerca: parole unite in AND di default (vedi --q-mode); "
        "la sintassi Lucene tipo `keywords_s:VAL` passa intatta.",
    ),
    q_mode: str = _q_mode_option(),
    bbox: str | None = typer.Option(None, "--bbox", help="Bounding box WGS84 xmin,ymin,xmax,ymax."),
    bbox_crs: str | None = typer.Option(
        None,
        "--bbox-crs",
        help="CRS della bbox. Supportati: EPSG:4326 (default implicito), CRS:84, WGS84.",
    ),
    org: str | None = typer.Option(
        None,
        "--org",
        help=(
            "Ente responsabile (EnteResponsabile_s) che contiene il testo, senza distinzione "
            'di maiuscole (es. --org "regione piemonte"). In AND con gli altri filtri.'
        ),
    ),
    org_exact: str | None = typer.Option(
        None,
        "--org-exact",
        help=(
            "Ente responsabile in forma esatta e case-sensitive su EnteResponsabile_s "
            '(es. --org-exact "Comune di Torino"). Alternativo a --org.'
        ),
    ),
    ipa: str | None = typer.Option(
        None,
        "--ipa",
        help=(
            "Codice IPA dell'ente titolare, il prefisso dell'id, senza distinzione di maiuscole; "
            "più codici separati da virgola (es. --ipa r_sardeg). Trova anche le schede senza "
            "ente responsabile. I codici: discover --what ipa --match <testo>."
        ),
    ),
    data_category: str | None = typer.Option(
        None,
        "--data-category",
        "-c",
        help="Categoria tematica ISO 19115 (es. planningCadastre). Vedi `discover`.",
    ),
    inspire_theme: str | None = typer.Option(
        None,
        "--inspire-theme",
        help=(
            "Tema INSPIRE per codice o nome, più temi separati da virgola (es. hy,ps). Cerca tutte "
            "le forme del tema nel catalogo. Solo dataset e serie. Elenco: discover --what inspire_themes."
        ),
    ),
    inspire_cluster: str | None = typer.Option(
        None,
        "--inspire-cluster",
        help="Cluster di temi INSPIRE, più cluster separati da virgola (es. mare-atmosfera). Elenco: discover --what inspire_themes.",
    ),
    open_data: bool = typer.Option(
        False,
        "--open",
        help="Solo le schede dichiarate open data (campo isOpendata non vuoto), come `open` negli output.",
    ),
    time: str | None = typer.Option(None, "--time", help="Intervallo temporale della risorsa yyyy-mm-dd/yyyy-mm-dd."),
    modified: str | None = typer.Option(None, "--modified", help="Intervallo modifica record nel catalogo yyyy-mm-dd/yyyy-mm-dd."),
    updated_from: str | None = typer.Option(
        None,
        "--updated-from",
        help="Filtra per data minima di aggiornamento metadato (yyyy-mm-dd, campo apiso_Modified_dt).",
    ),
    updated_to: str | None = typer.Option(
        None,
        "--updated-to",
        help="Filtra per data massima di aggiornamento metadato (yyyy-mm-dd, campo apiso_Modified_dt).",
    ),
    published_from: str | None = typer.Option(
        None,
        "--published-from",
        help="Filtra per data minima di pubblicazione (yyyy-mm-dd, campo apiso_PublicationDate_dt).",
    ),
    published_to: str | None = typer.Option(
        None,
        "--published-to",
        help="Filtra per data massima di pubblicazione (yyyy-mm-dd, campo apiso_PublicationDate_dt).",
    ),
    sort: str | None = typer.Option(
        None,
        "--sort",
        help=(
            "Ordinamento 'campo:asc|desc' su campo sortable (es. apiso_Modified_dt:desc). "
            "Attenzione: 'dateDescending'/'dateAscending' NON ordinano su RNDT. "
            "Vedi `discover --what sort_values`."
        ),
    ),
    start: int = typer.Option(1, "--start", help="Indice 1-based del primo record."),
    num: int = typer.Option(10, "--num", "-n", help="Numero massimo di record (max 5000)."),
    item_id: str | None = typer.Option(None, "--id", help="ID metadato specifico."),
    profile: str | None = typer.Option(
        None,
        "--profile",
        help=(
            "Preset colonne per output table/csv: default | gis | qgis. "
            "Se `--format` non è indicato, attiva da solo l'output table."
        ),
        case_sensitive=False,
    ),
    geolibre_link: bool = typer.Option(
        False,
        "--geolibre-link",
        help=(
            "Stampa solo l'indirizzo che apre la stessa ricerca in GeoLibre web, nel plugin "
            "openrndt-geolibre; i filtri che il plugin non ha vanno su stderr."
        ),
    ),
) -> None:
    """Cerca metadati nel RNDT."""
    profile_given = profile is not None
    profile = (profile or "default").lower()
    if profile not in {"default", "gis", "qgis"}:
        typer.echo("Profilo non supportato: usare `default`, `gis` oppure `qgis`.", err=True)
        raise typer.Exit(2)
    if profile_given:
        if not output.is_mode_explicit():
            output.set_mode("table")
        elif output.get_mode() in {"json", "compact"}:
            typer.echo(
                f"Avviso: --profile è ignorato con --format {output.get_mode()} "
                "(i preset di colonne valgono solo per table e csv).",
                err=True,
            )
    try:
        if item_id is not None:
            item_id = resolve_item_id(item_id)
        payload = do_search(
            q=q,
            q_mode=q_mode,
            bbox=bbox,
            bbox_crs=bbox_crs,
            org=org,
            org_exact=org_exact,
            ipa=ipa,
            data_category=data_category,
            inspire_theme=inspire_theme,
            inspire_cluster=inspire_cluster,
            open_data=open_data,
            time=time,
            modified=modified,
            updated_from=updated_from,
            updated_to=updated_to,
            published_from=published_from,
            published_to=published_to,
            sort=sort,
            start=start,
            num=num,
            fmt="json",
            item_id=item_id,
        )
    except json.JSONDecodeError:
        typer.echo("Risposta RNDT inattesa (JSON non valido).", err=True)
        raise typer.Exit(1)
    except (AmbiguousItemIdError, ItemNotFoundError) as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(1)
    except ValueError as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(2)
    except httpx.HTTPError as exc:
        _http_error(exc, sort=sort)
    if not isinstance(payload, dict):
        typer.echo("Risposta RNDT inattesa (non è un oggetto JSON).", err=True)
        raise typer.Exit(1)
    link = geolibre_search_url(
        q=q,
        q_mode=q_mode,
        bbox=bbox,
        bbox_crs=bbox_crs,
        org=org,
        org_exact=org_exact,
        ipa=ipa,
        data_category=data_category,
        inspire_theme=inspire_theme,
        inspire_cluster=inspire_cluster,
        open_data=open_data,
        time=time,
        modified=modified,
        updated_from=updated_from,
        updated_to=updated_to,
        published_from=published_from,
        published_to=published_to,
        sort=sort,
        item_id=item_id,
        view=None if bbox else results_bbox(payload),
    )
    if geolibre_link:
        typer.echo(link["url"])
        _link_warnings(link)
        return
    zero = _total_count(payload) == 0
    mode = output.get_mode()
    if mode == "json":
        # Il link accanto al totale: chi legge il JSON lo trova subito (#27).
        payload = {"total": payload.get("total"), "geolibre_search": link, **payload}
        output.emit(payload)
        if zero:
            _no_results_hint(q, bbox, data_category, time, org, org_exact, bool(inspire_theme or inspire_cluster), open_data)
        elif _uses_date_filters(sort, modified, updated_from, updated_to, published_from, published_to, time):
            typer.echo(_RAW_DATE_NOTE, err=True)
        return
    if mode == "compact":
        rows = compact_results(payload)
        if not rows:
            _no_results_hint(q, bbox, data_category, time, org, org_exact, bool(inspire_theme or inspire_cluster), open_data)
            return
        output.emit(payload, table_rows=rows)
        return
    if profile == "gis":
        rows = _gis_result_rows(payload)
    elif profile == "qgis":
        rows = _qgis_result_rows(payload)
    else:
        rows = _result_rows(payload)
    if not rows:
        _no_results_hint(q, bbox, data_category, time, org, org_exact, bool(inspire_theme or inspire_cluster), open_data)
        return
    title = f"RNDT — {payload.get('num', len(rows))} di {payload.get('total', '?')}"
    caption = _table_date_caption(rows[0])
    preset = profile in {"gis", "qgis"}
    if mode == "table":
        rows = _rows_for_table(rows, preset=preset)
    output.emit(payload, table_rows=rows, table_title=title, table_caption=caption, one_line=not preset)


@app.command()
def footprints(
    q: str | None = typer.Option(
        None,
        "--q",
        "-q",
        help="Testo di ricerca: parole unite in AND di default (vedi --q-mode).",
    ),
    q_mode: str = _q_mode_option(),
    bbox: str | None = typer.Option(None, "--bbox", help="Bounding box WGS84 xmin,ymin,xmax,ymax."),
    bbox_crs: str | None = typer.Option(
        None,
        "--bbox-crs",
        help="CRS della bbox. Supportati: EPSG:4326 (default implicito), CRS:84, WGS84.",
    ),
    org: str | None = typer.Option(
        None,
        "--org",
        help=(
            "Ente responsabile (EnteResponsabile_s) che contiene il testo, senza distinzione "
            'di maiuscole (es. --org "regione piemonte"). In AND con gli altri filtri.'
        ),
    ),
    org_exact: str | None = typer.Option(
        None,
        "--org-exact",
        help=(
            "Ente responsabile in forma esatta e case-sensitive su EnteResponsabile_s "
            '(es. --org-exact "Comune di Torino"). Alternativo a --org.'
        ),
    ),
    ipa: str | None = typer.Option(
        None,
        "--ipa",
        help=(
            "Codice IPA dell'ente titolare, il prefisso dell'id, senza distinzione di maiuscole; "
            "più codici separati da virgola (es. --ipa r_sardeg). Trova anche le schede senza "
            "ente responsabile. I codici: discover --what ipa --match <testo>."
        ),
    ),
    data_category: str | None = typer.Option(
        None,
        "--data-category",
        "-c",
        help="Categoria tematica ISO 19115 (es. planningCadastre). Vedi `discover`.",
    ),
    inspire_theme: str | None = typer.Option(
        None,
        "--inspire-theme",
        help=(
            "Tema INSPIRE per codice o nome, più temi separati da virgola (es. hy,ps). Cerca tutte "
            "le forme del tema nel catalogo. Solo dataset e serie. Elenco: discover --what inspire_themes."
        ),
    ),
    inspire_cluster: str | None = typer.Option(
        None,
        "--inspire-cluster",
        help="Cluster di temi INSPIRE, più cluster separati da virgola (es. mare-atmosfera). Elenco: discover --what inspire_themes.",
    ),
    open_data: bool = typer.Option(
        False,
        "--open",
        help="Solo le schede dichiarate open data (campo isOpendata non vuoto), come `open` negli output.",
    ),
    time: str | None = typer.Option(None, "--time", help="Intervallo temporale della risorsa yyyy-mm-dd/yyyy-mm-dd."),
    modified: str | None = typer.Option(None, "--modified", help="Intervallo modifica record nel catalogo yyyy-mm-dd/yyyy-mm-dd."),
    updated_from: str | None = typer.Option(
        None,
        "--updated-from",
        help="Filtra per data minima di aggiornamento metadato (yyyy-mm-dd, campo apiso_Modified_dt).",
    ),
    updated_to: str | None = typer.Option(
        None,
        "--updated-to",
        help="Filtra per data massima di aggiornamento metadato (yyyy-mm-dd, campo apiso_Modified_dt).",
    ),
    published_from: str | None = typer.Option(
        None,
        "--published-from",
        help="Filtra per data minima di pubblicazione (yyyy-mm-dd, campo apiso_PublicationDate_dt).",
    ),
    published_to: str | None = typer.Option(
        None,
        "--published-to",
        help="Filtra per data massima di pubblicazione (yyyy-mm-dd, campo apiso_PublicationDate_dt).",
    ),
    sort: str | None = typer.Option(
        None,
        "--sort",
        help=(
            "Ordinamento 'campo:asc|desc' su campo sortable (es. apiso_Modified_dt:desc). "
            "Attenzione: 'dateDescending'/'dateAscending' NON ordinano su RNDT. "
            "Vedi `discover --what sort_values`."
        ),
    ),
    start: int = typer.Option(1, "--start", help="Indice 1-based del primo record."),
    num: int = typer.Option(10, "--num", "-n", help="Numero massimo di record (max 5000)."),
) -> None:
    """Esporta footprint bbox come GeoJSON FeatureCollection (EPSG:4326)."""
    try:
        payload = do_search(
            q=q,
            q_mode=q_mode,
            bbox=bbox,
            bbox_crs=bbox_crs,
            org=org,
            org_exact=org_exact,
            ipa=ipa,
            data_category=data_category,
            inspire_theme=inspire_theme,
            inspire_cluster=inspire_cluster,
            open_data=open_data,
            time=time,
            modified=modified,
            updated_from=updated_from,
            updated_to=updated_to,
            published_from=published_from,
            published_to=published_to,
            sort=sort,
            start=start,
            num=num,
            fmt="json",
            item_id=None,
        )
    except json.JSONDecodeError:
        typer.echo("Risposta RNDT inattesa (JSON non valido).", err=True)
        raise typer.Exit(1)
    except ValueError as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(2)
    except httpx.HTTPError as exc:
        _http_error(exc, sort=sort)

    if not isinstance(payload, dict):
        typer.echo("Risposta RNDT inattesa (non è un oggetto JSON).", err=True)
        raise typer.Exit(1)

    features: list[dict[str, Any]] = []
    for result in cast(list[dict[str, Any]], payload.get("results", []) or []):
        feature = _bbox_feature(result)
        if feature is not None:
            features.append(feature)
    geojson: dict[str, Any] = {
        "type": "FeatureCollection",
        "crs": {"type": "name", "properties": {"name": "EPSG:4326"}},
        "features": features,
        "meta": {
            "total_results": payload.get("total"),
            "features_with_bbox": len(features),
            "start": payload.get("start"),
            "num": payload.get("num"),
        },
    }
    output.emit(geojson)
    if _total_count(payload) == 0:
        _no_results_hint(q, bbox, data_category, time, org, org_exact, bool(inspire_theme or inspire_cluster), open_data)


@app.command()
def get(
    item_id: str = typer.Argument(..., help="ID del metadato (es. age:D_E973_MARSAGLIA)."),
    as_xml: bool = typer.Option(False, "--xml", help="Restituisci XML ISO 19139 grezzo."),
    as_html: bool = typer.Option(False, "--html", help="Restituisci HTML."),
    as_raw: bool = typer.Option(
        False,
        "--raw",
        help="Busta Elasticsearch grezza (comportamento ante 3.3.0), senza normalizzazione.",
    ),
    map_link: bool = typer.Option(
        True,
        "--map-link/--no-map-link",
        help=(
            "Calcola geolibre_map_url (GeoLibre web col layer della scheda già sulla mappa) leggendo le "
            "capabilities dei WMS/WMTS e, se non bastano, i servizi ArcGIS REST. null: nessun layer trovato in questa scheda, ma la scheda del "
            "servizio collegato può averne uno. --no-map-link evita queste chiamate di rete."
        ),
    ),
) -> None:
    """Recupera il dettaglio di un singolo metadato.

    Con `--format json` (default) emette il documento normalizzato: gli stessi
    campi delle risposte di `search` più email/bbox/lineage/date del dato
    (vedi references/result-structure.md). `--raw` ripristina la busta
    Elasticsearch completa. `geolibre_map_url` apre GeoLibre web con il layer
    della scheda già sulla mappa, quando ce n'è uno disegnabile: legge le
    capabilities dei servizi, `--no-map-link` per non farlo.
    """
    if as_xml and as_html:
        raise typer.BadParameter("Specifica --xml oppure --html, non entrambi.")
    if as_raw and (as_xml or as_html):
        raise typer.BadParameter("--raw riguarda solo l'output JSON: non usarlo con --xml o --html.")
    if not (as_xml or as_html) and output.get_mode() in {"csv", "compact"}:
        typer.echo(
            "Il dettaglio di un metadato non è tabellare: usa --format json (default) o table.",
            err=True,
        )
        raise typer.Exit(1)
    try:
        if as_xml:
            output.emit_text(get_item_xml(item_id))
            return
        if as_html:
            output.emit_text(get_item_html(item_id))
            return
        payload = get_item(item_id)
    except (AmbiguousItemIdError, ItemNotFoundError) as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(1)
    except json.JSONDecodeError:
        typer.echo("Risposta RNDT inattesa (JSON non valido).", err=True)
        raise typer.Exit(1)
    except httpx.HTTPError as exc:
        _http_error(exc)
    if as_raw:
        output.emit(payload)
        return
    record = item_record(payload)
    if map_link:
        # Dopo `geolibre_url`: il secondo link è la stessa scheda con il layer sulla mappa.
        items = list(record.items())
        at = next((i for i, (k, _) in enumerate(items) if k == "geolibre_url"), len(items) - 1) + 1
        items.insert(at, ("geolibre_map_url", geolibre_map_url(payload)))
        record = dict(items)
    output.emit(record)


def _warn_not_probed(rows: list[dict[str, Any]]) -> None:
    """Avvisa su stderr dei servizi con troppi layer per provarli senza una scelta esplicita."""
    skipped = {r["service"]: r["getmap_error"] for r in rows if "layer da provare" in (r["getmap_error"] or "")}
    for service, reason in skipped.items():
        typer.echo(f"{service}: {reason}. Con --probe record si provano tutti, con --probe none nessuno.", err=True)


@app.command()
def resources(
    item_ids: list[str] = typer.Argument(
        ...,
        help="ID di uno o più metadati (es. age:D_E973_MARSAGLIA). Più ID = health-check in batch.",
    ),
    check: bool = typer.Option(
        True,
        "--check/--no-check",
        help="Verifica la raggiungibilità HTTP di ogni endpoint trovato.",
    ),
    layers: bool = typer.Option(
        False,
        "--layers",
        help="Legge le GetCapabilities di ogni WMS e WMTS e la descrizione di ogni servizio ArcGIS REST ed elenca i layer, ognuno con un geolibre_url che lo mette sulla mappa (WMTS: solo in griglia Web Mercator, con CORS provato su una tile). Per WMS e ArcGIS fa anche una GetMap di prova: vedi --probe. Sostituisce --check.",
    ),
    probe: str | None = typer.Option(
        None,
        "--probe",
        help="Con --layers: GetMap di prova sui layer WMS e ArcGIS, a una scala che il layer disegna; esito in getmap (ok, server-error, no-response) e getmap_error. record: solo i layer della scheda (tutti, per una scheda di servizio); all: tutti i layer dei servizi; none: nessuna prova. Senza --probe vale record, ma un servizio con più di 20 layer da provare non viene provato: un avviso su stderr dice quanti sono.",
    ),
) -> None:
    """Estrae risorse fruibili (WMS/WMTS/WFS/download) e, opzionalmente, le verifica."""
    if probe is not None and not layers:
        typer.echo("--probe vale solo con --layers.", err=True)
        raise typer.Exit(2)
    if probe is not None and probe not in {"record", "all", "none"}:
        typer.echo(f"--probe non valido: {probe!r} (record, all, none).", err=True)
        raise typer.Exit(2)
    if layers:
        check = False
    batch = len(item_ids) > 1
    entries: list[dict[str, Any]] = []
    for item_id in item_ids:
        entry: dict[str, Any] = {"id": item_id}
        try:
            payload = get_item(item_id)
        except (AmbiguousItemIdError, ItemNotFoundError) as exc:
            entry["error"] = str(exc)
            entries.append(entry)
            continue
        except json.JSONDecodeError:
            entry["error"] = "Risposta RNDT inattesa (JSON non valido)."
            entries.append(entry)
            continue
        except httpx.HTTPError as exc:
            if batch:
                if isinstance(exc, httpx.HTTPStatusError):
                    entry["error"] = f"Errore HTTP {exc.response.status_code}"
                else:
                    entry["error"] = f"Errore di rete ({type(exc).__name__})"
                entries.append(entry)
                continue
            _http_error(exc)

        rows = extract_resources(payload)
        if check:
            rows_checked = check_resources(rows)
        else:
            rows_checked = rows
        entry["count"] = len(rows_checked)
        entry["checked"] = check
        entry["resources"] = rows_checked
        if layers:
            # id risolto (un UUID nudo diventa prefisso:uuid): è quello che il plugin apre
            record_type = (payload.get("_source") or {}).get("apiso_Type_s")
            entry["layers"] = list_layers(
                payload.get("_id") or item_id,
                rows,
                title=item_record(payload).get("title"),
                probe=probe or "record",
                record_type=record_type if isinstance(record_type, str) else None,
                probe_limit=PROBE_LIMIT if probe is None else None,
            )
            if probe is None:
                _warn_not_probed(entry["layers"])
        entries.append(entry)

    if not batch:
        # Formato storico: il payload del singolo metadato al primo livello.
        entry = entries[0]
        if "error" in entry:
            typer.echo(entry["error"], err=True)
            raise typer.Exit(1)
        response = dict(entry)
        mode = output.get_mode()
        if mode == "json":
            output.emit(response)
            return
        if not response.get("resources"):
            typer.echo("Nessuna risorsa fruibile trovata per il metadato.", err=True)
            return
        if layers:
            if not response["layers"]:
                typer.echo("Nessun servizio WMS, WMTS o ArcGIS REST nel metadato.", err=True)
                return
            output.emit(response, table_rows=response["layers"], table_title=f"RNDT layers — {item_ids[0]}")
            return
        output.emit(response, table_rows=response["resources"], table_title=f"RNDT resources — {item_ids[0]}")
        return

    mode = output.get_mode()
    if mode == "json":
        output.emit({"count": len(entries), "checked": check, "results": entries})
        return
    rows_all: list[dict[str, Any]] = []
    for entry in entries:
        if "error" in entry:
            rows_all.append({"id": entry["id"], "error": entry["error"]})
            continue
        for r in entry.get("layers" if layers else "resources") or []:
            rows_all.append({"id": entry["id"], **r})
    if not rows_all:
        typer.echo("Nessuna risorsa fruibile trovata.", err=True)
        return
    output.emit(
        {"count": len(entries), "checked": check, "results": entries},
        table_rows=rows_all,
        table_title=f"RNDT resources — {len(entries)} metadati",
    )


@app.command()
def discover(
    what: str = typer.Option(
        "all",
        "--what",
        help="Sezione: all|data_categories|sort_values|output_formats|search_params|lucene_fields|ipa|inspire_themes.",
    ),
    match: str | None = typer.Option(
        None,
        "--match",
        help=(
            "Con --what ipa: solo i codici il cui codice, nome IPA, acronimo o ente contiene il testo. "
            "Se nessuno lo contiene, gli enti dell'anagrafica IPA senza schede nel RNDT."
        ),
    ),
) -> None:
    """Codelist e parametri validi (nessuna chiamata di rete)."""
    if what == "ipa":
        codes = find_ipa(match) if match else ipa_vocabulary()
        if match and not codes:
            # Ripiego sull'anagrafica IPA: il nome è giusto ma l'ente non pubblica sul RNDT (#44).
            codes = find_ipa_registry(match)
            if codes:
                typer.echo(
                    f"Nessun codice IPA nel vocabolario contiene '{match}'. Dall'anagrafica IPA, "
                    f"{len(codes)} {'ente' if len(codes) == 1 else 'enti'} senza schede nel RNDT.",
                    err=True,
                )
        if output.get_mode() == "json":
            output.emit({"generato": ipa_vocabulary_date(), "codici": codes})
            return
        rows = [
            {
                "codice": c["codice"],
                "nome_ipa": c["nome_ipa"] or "",
                "acronimo": c["acronimo"] or "",
                "categoria": c["nome_categoria"] or "",
                "schede": c["schede"],
                "enti": " | ".join(c["enti"]),
            }
            for c in codes
        ]
        if not rows:
            typer.echo(f"Nessun codice IPA nel vocabolario né ente nell'anagrafica IPA contiene '{match}'.", err=True)
            return
        output.emit(codes, table_rows=rows, table_title=f"Codici IPA nel RNDT (vocabolario del {ipa_vocabulary_date()})")
        return
    if match is not None:
        raise typer.BadParameter("--match vale solo con --what ipa.")
    if what == "inspire_themes":
        tree = codelists.inspire_tree()
        rows = [
            {"cluster": c["cluster"], "nome_cluster": c["nome"], "codice": t["codice"], "tema": t["it"], "tema_en": t["en"]}
            for c in tree
            for t in c["temi"]
        ]
        output.emit(tree, table_rows=rows, table_title="Cluster e temi INSPIRE")
        return
    full = codelists.codelist_payload()
    if what == "all":
        if output.get_mode() == "json":
            output.emit(full)
        else:
            for section, table in full.items():
                rows = [{"value": k, "description": v} for k, v in table.items()]
                output.emit(table, table_rows=rows, table_title=section)
        return
    if what not in full:
        raise typer.BadParameter(
            f"Sezione sconosciuta: {what}. Disponibili: {', '.join(['all', *full.keys(), 'inspire_themes'])}."
        )
    values = full[what]
    if output.get_mode() == "json":
        output.emit(values)
    else:
        rows = [{"value": k, "description": v} for k, v in values.items()]
        output.emit(values, table_rows=rows, table_title=what)


def main() -> None:
    app()


if __name__ == "__main__":
    main()
