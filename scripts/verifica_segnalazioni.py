"""Verifica quali segnalazioni fatte ad AgID sul RNDT sono ancora attuali.

Accompagna `docs/segnalazioni-rndt-agid.md` (fuori da git) e la tabella in
`knowledge/api/known-issues.md`. Ogni voce di SEGNALAZIONI ha un interruttore:

    True   ancora aperta, si verifica a ogni giro
    False  risolta, si salta

Quando una voce esce RISOLTA: controllare a mano, mettere False con la data e
aggiornare i due documenti. Con `--tutte` si provano anche le risolte, per
accorgersi se una è tornata.

    uv run python scripts/verifica_segnalazioni.py            # solo quelle a True
    uv run python scripts/verifica_segnalazioni.py --tutte
    uv run python scripts/verifica_segnalazioni.py --solo 3 8 # i punti 3 e 8, anche se a False

Alla fine controlla anche la data di «Ultima modifica» della pagina ufficiale
delle API: se non è più PAGINA_VISTA, la pagina va riletta (può avere novità che
le prove non guardano), poi si aggiorna la data qui.

Una prova che non va in porto (rete, risposta inattesa) è NON CONCLUSA, mai RISOLTA.
"""

from __future__ import annotations

import argparse
import html
import re
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from functools import cache
from typing import Any, NamedTuple

import httpx

REST = "https://geodati.gov.it/RNDT/rest/metadata"
CSW = "https://geodati.gov.it/RNDT/csw"
PAGINA = "https://geodati.gov.it/geoportale/strumenti/api-rest"
PAGINA_VISTA = "06/11/2026"  # ultima versione letta per intero, il 2026-12-30
GUIDA_CSW = "https://geodati.gov.it/geoportale/images/struttura/documenti/RNDT_guida_operativa_csw_v1.0.pdf"

client = httpx.Client(timeout=60, headers={"User-Agent": "openrndt-verifica (+https://github.com/ondata/openrndt)"})

# Una prova dice se il problema c'è ancora, e che cosa ha visto.
Esito = tuple[bool, str]


# --- richieste ----------------------------------------------------------------


def cerca(**params: Any) -> dict[str, Any]:
    r = client.get(f"{REST}/search", params={"num": 1, "f": "json", **params})
    r.raise_for_status()
    return r.json()


def conta(q: str) -> int:
    return totale(cerca(q=q))


def totale(risposta: dict[str, Any]) -> int:
    n = risposta["total"]
    return n["value"] if isinstance(n, dict) else n


def ordine(sort: str) -> list[str]:
    ids = [r["id"] for r in cerca(q="catasto", num=5, sort=sort)["results"]]
    if len(ids) < 5:
        raise ValueError("meno di 5 risultati")
    return ids


@cache
def pagina() -> str:
    r = client.get(PAGINA, follow_redirects=True)
    r.raise_for_status()
    testo = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", r.text)))
    if "Accesso ai dati tramite API REST" not in testo:
        raise ValueError("la pagina non è quella attesa")
    return testo


def csw(filtro: str = "", sort: str = "") -> str:
    vincolo = f'<csw:Constraint version="1.1.0"><ogc:Filter>{filtro}</ogc:Filter></csw:Constraint>' if filtro else ""
    if sort:
        campo, verso = sort.split()
        sort = (
            f"<ogc:SortBy><ogc:SortProperty><ogc:PropertyName>{campo}</ogc:PropertyName>"
            f"<ogc:SortOrder>{verso}</ogc:SortOrder></ogc:SortProperty></ogc:SortBy>"
        )
    corpo = (
        '<?xml version="1.0"?><csw:GetRecords xmlns:csw="http://www.opengis.net/cat/csw/2.0.2" '
        'xmlns:ogc="http://www.opengis.net/ogc" xmlns:apiso="http://www.opengis.net/cat/csw/apiso/1.0" '
        'service="CSW" version="2.0.2" resultType="results" maxRecords="5"><csw:Query typeNames="csw:Record">'
        f"<csw:ElementSetName>brief</csw:ElementSetName>{vincolo}{sort}</csw:Query></csw:GetRecords>"
    )
    r = client.post(CSW, content=corpo.encode(), headers={"Content-Type": "application/xml"})
    if "SearchResults" not in r.text and "ExceptionReport" not in r.text:
        raise ValueError(f"risposta CSW inattesa (HTTP {r.status_code})")
    return r.text


def csw_id(sort: str) -> list[str]:
    ids = re.findall(r"<dc:identifier[^>]*>([^<]+)", csw(sort=sort))
    if not ids:
        raise ValueError("nessun identificativo nella risposta CSW")
    return ids


def csw_totale(xml: str) -> str:
    trovato = re.search(r'numberOfRecordsMatched="([^"]*)"', xml)
    if not trovato:
        raise ValueError("numberOfRecordsMatched assente")
    return trovato[1]


# --- prove --------------------------------------------------------------------


def sort_documentato() -> Esito:
    vecchi = [v for v in ("dateDescending", "dateAscending") if v in pagina()]
    return bool(vecchi), f"valori non funzionanti in pagina: {vecchi or 'nessuno'}"


def sort_per_data_del_dato() -> Esito:
    campi = ("apiso_CreationDate_dt", "apiso_PublicationDate_dt", "apiso_RevisionDate_dt")
    fermi = [c for c in campi if ordine(f"{c}:desc") == ordine(f"{c}:asc")]
    return bool(fermi), f"stesso ordine in asc e desc: {', '.join(fermi) or 'nessuno'}"


def csw_esempio_guida() -> Esito:
    filtro = (
        '<ogc:PropertyIsLike wildCard="*" singleChar="?" escapeChar="\\"><ogc:PropertyName>apiso:identifier'
        "</ogc:PropertyName><ogc:Literal>r_ligur*</ogc:Literal></ogc:PropertyIsLike>"
    )
    n = csw_totale(csw(filtro))
    return n in {"0", "[object Object]"}, f"esempio 2.2.1: {n} schede"


def csw_sortby() -> Esito:
    fermi = [c for c in ("apiso:Modified", "apiso:Title") if csw_id(f"{c} DESC") == csw_id(f"{c} ASC")]
    return bool(fermi), f"stesso ordine in ASC e DESC: {', '.join(fermi) or 'nessuno'}"


def csw_intervallo_date() -> Esito:
    r = csw(
        "<ogc:PropertyIsGreaterThanOrEqualTo><ogc:PropertyName>apiso:Modified</ogc:PropertyName>"
        "<ogc:Literal>2025-01-01</ogc:Literal></ogc:PropertyIsGreaterThanOrEqualTo>"
    )
    if "is not supported" in r:
        return True, "PropertyIsGreaterThanOrEqualTo non supportato"
    return False, f"PropertyIsGreaterThanOrEqualTo accettato: {csw_totale(r)} schede"


def csw_kvp() -> Esito:
    r = client.get(CSW, params={
        "service": "CSW", "version": "2.0.2", "request": "GetRecords", "typeNames": "csw:Record", "resultType": "hits",
        "constraintLanguage": "CQL_TEXT", "constraint_language_version": "1.1.0", "constraint": "AnyText like '%zzzzqqqq%'",
    })
    n = csw_totale(r.text)
    return n != "0", f"vincolo impossibile: {n} schede"


def csw_guida() -> Esito:
    r = client.head(GUIDA_CSW)
    if r.status_code != 200:
        return False, f"la guida v1.0 risponde {r.status_code}: cercare la nuova"
    data = r.headers.get("last-modified", "")
    return "13 Jun 2026" in data, f"guida v1.0 datata {data}"


def ip_privato() -> Esito:
    link = str(cerca(q="catasto")["results"][0]["links"])
    capabilities = client.get(CSW, params={"service": "CSW", "version": "2.0.2", "request": "GetCapabilities"}).text
    dove = [nome for nome, testo in (("REST", link), ("CSW", capabilities)) if "192.168." in testo]
    return bool(dove), f"IP privato in: {', '.join(dove) or 'nessuno'}"


def data_category() -> Esito:
    return "dataCategory" in pagina(), f"dataCategory in pagina: {'sì' if 'dataCategory' in pagina() else 'no'}"


def licenze() -> Esito:
    a = conta("isOpendata:*CC*")
    b = conta("isOpendata:*CC* OR apiso_AccessConstraints_s:*CC* OR apiso_OtherConstraints_s:*CC*")
    return a != b, f"licenze CC: {a} in isOpendata, {b} cercando nei tre campi"


def facet() -> Esito:
    con, senza = cerca(q="catasto", facet="EnteResponsabile_s"), cerca(q="catasto")
    nuove = sorted(set(con) - set(senza))
    return not nuove, f"chiavi in più con facet: {nuove or 'nessuna'}"


def comune_di_bologna() -> Esito:
    n = conta('EnteResponsabile_s:"Comune di Bologna" OR apiso_Identifier_s:c_a944*')
    return n == 0, f"{n} schede"


def ruoli() -> Esito:
    for r in cerca(q="contact_organizations_s:*Bologna*", num=20)["results"]:
        s = r["_source"]
        enti, ruolo = s.get("contact_organizations_s"), s.get("apiso_ResponsiblePartyRole_txt")
        if isinstance(enti, list) and len(set(enti)) > 1:
            return not isinstance(ruolo, list), f"{r['id']}: {len(set(enti))} enti, ruolo {ruolo!r}"
    raise ValueError("nessuna scheda con più enti nel campione")


def campo_ipa() -> Esito:
    campi = sorted(k for k in cerca(q="catasto")["results"][0]["_source"] if "ipa" in k.lower())
    return not campi, f"campi con «ipa» nel nome: {campi or 'nessuno'}"


def prefissi() -> Esito:
    casi = {
        "istgemil": conta(r"apiso_Identifier_s:istgemil\:*"),
        "senza due punti": conta("NOT apiso_Identifier_s:/.*:.*/"),
        "arpav_ve": conta(r"apiso_Identifier_s:arpav_ve\:*"),
    }
    return any(casi.values()), ", ".join(f"{k} {v}" for k, v in casi.items())


def maiuscole() -> Esito:
    minuscolo, maiuscolo = conta(r"apiso_Identifier_s:pcm\:*"), conta(r"apiso_Identifier_s:PCM\:*")
    return minuscolo == 0 and maiuscolo > 0, f"pcm {minuscolo}, PCM {maiuscolo}"


def id_diversi() -> Esito:
    # Una scheda per ciascuno dei casi trovati nella scansione del 2026-12-30.
    casi = {
        "AGEA": "agea:OI:ORTOIMMAGINI:m004",
        "AVEPA": "avepa:000037:20261221:161257",
        "Milano": "c_f205:c54c4e0a-c551-4806-bac2-9508252899b8",
        "INGV": "ingv:https://data.ingv.it/metadata/iso19115/388.xml",
    }
    diversi, trovati = [], 0
    for ente, fileid in casi.items():
        for r in cerca(q=f'fileid:"{fileid}"', num=5)["results"]:
            trovati += 1
            if r["id"] != fileid:
                diversi.append(ente)
    if not trovati:
        raise ValueError("nessuna delle schede di prova è più in catalogo")
    return bool(diversi), f"id diverso dal fileid: {', '.join(diversi) or 'nessuno'} ({trovati} schede di prova)"


def bbox_malformata() -> Esito:
    tutto = conta("*:*")
    ignorate = [b for b in ("non,valido", "12,45,11") if totale(cerca(bbox=b)) == tutto]
    invertita = client.get(f"{REST}/search", params={"bbox": "12,45,11,44", "num": 1, "f": "json"}).status_code
    return bool(ignorate) or invertita >= 500, f"ignorate: {ignorate or 'nessuna'}; invertita: HTTP {invertita}"


def campo_updated() -> Esito:
    schede = [r for r in cerca(q="*:*", num=50, start=3000)["results"] if r["_source"].get("apiso_Modified_dt")]
    uguali = sum(r["updated"][:19] == r["_source"]["apiso_Modified_dt"][:19] for r in schede)
    if not schede:
        raise ValueError("nessuna scheda nel campione")
    return uguali < len(schede), f"updated uguale alla data del metadato in {uguali} schede su {len(schede)}"


def operatore_or() -> Esito:
    detto = "default fra i termini è OR" in pagina()
    return not detto, f"operatore OR spiegato in pagina: {'sì' if detto else 'no'}"


def item_inesistente() -> Esito:
    r = client.get(f"{REST}/item/xx:non-esiste")
    return r.status_code == 200, f"HTTP {r.status_code}"


def nomi_dei_campi() -> Esito:
    sbagliati = [n for n in ("keyword_s", "isOpenData") if n in pagina()]
    return bool(sbagliati), f"nomi sbagliati in pagina: {sbagliati or 'nessuno'}"


def parametro_modified() -> Esito:
    detto = "diverso da apiso_Modified_dt" in pagina()
    return not detto, f"significato di modified spiegato in pagina: {'sì' if detto else 'no'}"


def limite_num() -> Esito:
    detto = "Valore massimo: 5000" in pagina()
    return detto, f"«Valore massimo: 5000» in pagina: {'sì' if detto else 'no'}"


# --- segnalazioni -------------------------------------------------------------


class Segnalazione(NamedTuple):
    punto: str
    testo: str
    da_verificare: bool
    prova: Callable[[], Esito] | None  # None: si controlla solo a mano
    nota: str = ""


SEGNALAZIONI = [
    Segnalazione("1", "«Considera valori vuoti» esclude le schede con date vuote", False, None, "risolta, riprovata nell'interfaccia il 2026-12-24"),
    Segnalazione("2a", "Valori di sort documentati che non ordinano", False, sort_documentato, "risolta, pagina del 2026-07-31"),
    Segnalazione("2b", "Nessun ordinamento per una data del dato", True, sort_per_data_del_dato),
    Segnalazione("3a", "CSW: gli esempi della guida non danno risultati", False, csw_esempio_guida, "risolta, vista il 2026-09-04"),
    Segnalazione("3b", "CSW: SortBy ignorato", True, csw_sortby),
    Segnalazione("3c", "CSW: nessun filtro per intervallo di date", True, csw_intervallo_date),
    Segnalazione("3d", "CSW: vincolo ignorato nelle richieste GET", True, csw_kvp),
    Segnalazione("3e", "CSW: guida operativa ferma alla v1.0", True, csw_guida),
    Segnalazione("4", "Link con indirizzo IP privato", False, ip_privato, "risolta, vista il 2026-09-04"),
    Segnalazione("5", "dataCategory documentato ma non filtra", False, data_category, "risolta, tolto dalla pagina del 2026-07-31"),
    Segnalazione("6a", "Licenze sparse in tre campi, non normalizzate", True, licenze),
    Segnalazione("6b", "Nessuna aggregazione (facet ignorato)", True, facet),
    Segnalazione("7a", "Comune di Bologna assente come ente", True, comune_di_bologna, "dipende da Regione Emilia-Romagna"),
    Segnalazione("7b", "Ruolo scollegato dall'organizzazione", True, ruoli),
    Segnalazione("7c", "Nessun campo con il codice IPA", True, campo_ipa),
    Segnalazione("7d", "Prefissi che non sono codici IPA (IGM, ARPAV)", True, prefissi, "dipende dagli enti"),
    Segnalazione("7e", "Prefisso IPA maiuscolo: la ricerca distingue", True, maiuscole),
    Segnalazione("8", "Id del catalogo diverso da quello del metadato", True, id_diversi),
    Segnalazione("A", "Bbox malformata ignorata o errore 500", True, bbox_malformata),
    Segnalazione("B", "updated non è la data di modifica del metadato", True, campo_updated),
    Segnalazione("C", "Operatore OR implicito, non detto in pagina", False, operatore_or, "risolta, pagina del 2026-11-06"),
    Segnalazione("D", "Una scheda inesistente risponde 200", True, item_inesistente),
    Segnalazione("N1", "Nomi di campo sbagliati in pagina", False, nomi_dei_campi, "risolta, pagina del 2026-11-06"),
    Segnalazione("N2", "modified: non è detto quale data usa", False, parametro_modified, "risolta, pagina del 2026-11-06"),
    Segnalazione("N3", "num: massimo dichiarato e non applicato", False, limite_num, "risolta, pagina del 2026-11-06"),
]


def verifica(s: Segnalazione) -> tuple[str, str]:
    if s.prova is None:
        return "A MANO", s.nota
    try:
        presente, visto = s.prova()
    except (httpx.HTTPError, ValueError, KeyError, IndexError) as exc:
        return "NON CONCLUSA", f"{type(exc).__name__}: {exc}"[:150]
    if presente:
        return ("aperta" if s.da_verificare else "TORNATA"), visto
    return ("RISOLTA" if s.da_verificare else "ok"), visto


def data_pagina() -> str:
    """Avviso sulla data della pagina delle API rispetto all'ultima letta."""
    try:
        trovata = re.search(r"Ultima modifica: (\d{2}/\d{2}/\d{4})", pagina())
    except (httpx.HTTPError, ValueError) as exc:
        return f"Pagina delle API: NON CONCLUSA ({type(exc).__name__}: {exc})"[:150]
    if not trovata:
        return f"Pagina delle API: NON CONCLUSA (data di ultima modifica non trovata in {PAGINA})"
    if trovata[1] == PAGINA_VISTA:
        return f"Pagina delle API: invariata, ultima modifica {PAGINA_VISTA}"
    return f"Pagina delle API: CAMBIATA il {trovata[1]} (vista quella del {PAGINA_VISTA}): rileggere {PAGINA}, poi aggiornare PAGINA_VISTA"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--tutte", action="store_true", help="prova anche le segnalazioni a False")
    parser.add_argument("--solo", nargs="+", metavar="PUNTO", help="solo questi punti, es. 3 8 N1")
    args = parser.parse_args()

    if args.solo:
        voluti = {p.upper() for p in args.solo}
        scelte = [s for s in SEGNALAZIONI if s.punto.upper() in voluti or re.sub(r"[a-z]$", "", s.punto) in voluti]
        if not scelte:
            parser.error(f"nessun punto fra {', '.join(s.punto for s in SEGNALAZIONI)}")
    else:
        scelte = [s for s in SEGNALAZIONI if s.da_verificare or args.tutte]

    with ThreadPoolExecutor(6) as pool:
        esiti = list(pool.map(verifica, scelte))
    for s, (stato, visto) in zip(scelte, esiti, strict=True):
        print(f"{s.punto:<3} {stato:<13} {s.testo}\n{'':17} {visto}")
    print()
    for stato, invito in (
        ("RISOLTA", "controllare a mano, poi mettere False nello script e aggiornare i documenti"),
        ("TORNATA", "era risolta: controllare a mano, poi rimettere True"),
        ("NON CONCLUSA", "riprovare"),
    ):
        punti = [s.punto for s, (e, _) in zip(scelte, esiti, strict=True) if e == stato]
        if punti:
            print(f"{stato}: {', '.join(punti)} ({invito})")
    print(f"{sum(e == 'aperta' for e, _ in esiti)} aperte su {len(scelte)} provate")
    if not args.solo:
        print(data_pagina())


if __name__ == "__main__":
    main()
