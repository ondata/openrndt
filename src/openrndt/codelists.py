"""Codelist statiche RNDT/ISO 19115.

Tutto ciò che è enumerabile lato API e non richiede chiamate di rete.
Permette al comando `discover` di funzionare offline.
"""

from __future__ import annotations

from typing import Any

# ISO 19115 — TopicCategoryCode (categorie tematiche dataset).
# Fonte: https://standards.iso.org/iso/19115/resources/Codelists/cat/codelists.xml#MD_TopicCategoryCode
DATA_CATEGORIES: dict[str, str] = {
    "farming": "Agricoltura",
    "biota": "Biota — flora e fauna naturali",
    "boundaries": "Confini amministrativi e legali",
    "climatologyMeteorologyAtmosphere": "Climatologia, meteorologia, atmosfera",
    "economy": "Economia",
    "elevation": "Altimetria",
    "environment": "Ambiente",
    "geoscientificInformation": "Informazioni geoscientifiche",
    "health": "Salute",
    "imageryBaseMapsEarthCover": "Cartografia di base, immagini, copertura del suolo",
    "intelligenceMilitary": "Intelligence, difesa",
    "inlandWaters": "Acque interne",
    "location": "Posizione (indirizzi, toponimi)",
    "oceans": "Oceani",
    "planningCadastre": "Pianificazione e catasto",
    "society": "Società",
    "structure": "Strutture (edifici, infrastrutture)",
    "transportation": "Trasporti",
    "utilitiesCommunication": "Utility e comunicazioni",
}

# Valori per il parametro `sort` (vedi ref/rest-api-rndt.md).
#
# IMPORTANTE (verificato live): il meccanismo reale è `campo:asc|desc` su un campo
# Elasticsearch *sortable* (keyword `_s`, data `_dt`, intero `_i`). I valori
# "amichevoli" `dateDescending`/`dateAscending`, sulla pagina ufficiale fino al 31/07/2026,
# NON ordinano (su RNDT restituiscono ordine identico fra loro → ignorati;
# riconfermato 2026-07-17). Il sort su `title` (campo text) in passato dava errore
# "Fielddata is disabled", ma dal 2026-07-17 risulta funzionare: i campi garantiti
# sortable restano `_s`/`_dt`/`_i`. Non esiste un campo data-di-pubblicazione
# ordinabile.
SORT_VALUES: dict[str, str] = {
    "apiso_Modified_dt:desc": "Per data: ultimi metadati modificati per primi (proxy migliore per 'più recenti').",
    "apiso_Modified_dt:asc": "Per data: metadati modificati meno di recente per primi.",
    "sys_modified_dt:desc": "Per data di reindex catalogo (poco utile: valori ravvicinati).",
    "title:asc": "Per titolo, dalla A alla Z.",
    "title:desc": "Per titolo, dalla Z alla A.",
    "relevance": "Per rilevanza: è l'ordine predefinito, lo stesso che si ha senza --sort.",
    "dateDescending": "⚠️ NON ordina (ignorato). Era nella pagina ufficiale fino al 31/07/2026.",
    "dateAscending": "⚠️ NON ordina (ignorato). Era nella pagina ufficiale fino al 31/07/2026.",
}

# Formati output del parametro `f`.
OUTPUT_FORMATS: dict[str, str] = {
    "json": "JSON (default)",
    "json-source": "JSON sorgente Elasticsearch (_source grezzo)",
    "atom": "Atom Feed",
    "csw": "Catalog Service Web (XML OGC)",
    "rss": "RSS Feed",
    "csv": "Comma Separated Values",
    "kml": "KML",
    "eros": "Formato proprietario",
}

# Parametri principali dell'endpoint /rest/metadata/search.
SEARCH_PARAMS: dict[str, str] = {
    "q": (
        "Testo libero o query Lucene. Dalla 3.4.0 la CLI unisce in AND le parole di "
        "testo libero (`--q-mode all`, default; `any` per l'OR, `lucene` per passare "
        "la q intatta). Una q con sintassi Lucene (`campo:valore`, virgolette, "
        "parentesi, AND/OR/NOT, -termine, +termine, termine~1, termine^2) passa "
        "intatta, e lì l'API usa "
        "l'OR fra termini separati da spazio (verificato 2026-08-30: `catasto "
        "siciliana` = `catasto OR siciliana`): in una query Lucene scrivi AND esplicito. "
        "-termine per escludere, virgolette per frase esatta, wildcard * (zero o più "
        "char) e ? (un char), anche iniziale e anche su campo esplicito (*palerm*, "
        "EnteResponsabile_s:*Siciliana). I campi _s sono case-sensitive, i _txt no. "
        "Esclusione: (suolo -natura). Raggruppamento: (termine1 termine2). "
        "Date: campo_dt:[2024-01-01T00:00:00Z TO *]. Interi: campo_i:[1 TO 10000]. "
        "Vedi `discover --what lucene_fields` per i campi disponibili."
    ),
    "bbox": "Bounding box WGS84 nel formato xmin,ymin,xmax,ymax.",
    "bbox_crs": "Parametro CLI (non API): CRS esplicito della bbox. Supportati EPSG:4326, CRS:84, WGS84.",
    "dataCategory": "Una o più categorie ISO 19115 separate da virgola.",
    "inspire_theme": (
        "Parametro CLI (non API): uno o più temi INSPIRE per codice o nome, separati da "
        "virgola, in OR. Cerca tutte le forme del tema nel catalogo. Solo dataset e serie: "
        "i servizi non hanno il tema. Elenco: `discover --what inspire_themes`."
    ),
    "inspire_cluster": (
        "Parametro CLI (non API): uno o più dei 9 cluster di temi INSPIRE, separati da "
        "virgola, in OR. Elenco: `discover --what inspire_themes`."
    ),
    "open_data": (
        "Parametro CLI `--open` (non API): solo le schede dichiarate open data, tradotto in "
        "`_exists_:isOpendata`, la regola indicata da AgID. Chi dichiara la licenza solo nei "
        "vincoli d'uso resta fuori."
    ),
    "time":"Intervallo temporale della risorsa yyyy-mm-dd/yyyy-mm-dd.",
    "modified": "Intervallo di modifica del record nel catalogo yyyy-mm-dd/yyyy-mm-dd. Diverso da `time`: filtra quando il metadato è stato aggiornato nel RNDT, non la copertura temporale della risorsa.",
    "org": (
        "Parametro CLI (non API): ente responsabile che contiene il testo, senza "
        "distinzione di maiuscole, tradotto in espressione regolare Lucene su "
        "EnteResponsabile_s (`regione piemonte` → /.*[rR][eE][gG]….*/), lo stesso filtro "
        "del plugin openrndt-geolibre. Preferirlo alle wildcard su contact_organizations_s, "
        "che sono case-sensitive e prendono anche i record di altri enti che nominano "
        "quel territorio."
    ),
    "org_exact": (
        "Parametro CLI (non API): ente responsabile in forma esatta e case-sensitive, "
        "tradotto in clausola su EnteResponsabile_s. Alternativo a `org`."
    ),
    "updated_from/updated_to": "Parametro CLI (non API): range date yyyy-mm-dd tradotto in clausola Lucene su apiso_Modified_dt.",
    "published_from/published_to": "Parametro CLI (non API): range date yyyy-mm-dd tradotto in clausola Lucene su apiso_PublicationDate_dt.",
    "profile": (
        "Parametro CLI (non API): preset colonne output per table/csv (`default`, `gis`, `qgis`). "
        "Senza `--format` attiva da solo l'output table."
    ),
    "sort": "Ordinamento 'campo:asc|desc' su campo sortable (es. apiso_Modified_dt:desc). ⚠️ 'dateDescending'/'dateAscending' NON ordinano su RNDT. Vedi SORT_VALUES.",
    "start": "Posizione del primo record (1-based, default 1).",
    "num": "Numero massimo di risultati (default 10, max 5000).",
    "f": "Formato output (vedi OUTPUT_FORMATS).",
    "id": "Filtra per ID metadato.",
}


# Campi Elasticsearch/_source interrogabili via sintassi Lucene nel parametro `q`.
# Fonte: ispezione della risposta JSON di qualunque metadato RNDT (`openrndt get <id>`).
#
# Suffissi e wildcard:
#   _txt  campo analizzato (tokenizzato, lowercase): wildcard trailing e leading OK
#         (palerm*, *palerm*), case-insensitive.
#   _s    campo keyword (non analizzato, case-sensitive): wildcard trailing e leading OK
#         (Palerm*, *Siciliana); con la maiuscola sbagliata il risultato è 0.
#   Riverificato su API reale il 2026-08-29/30: il leading wildcard funziona ovunque.
#   _dt   campo data ISO 8601: usare range [2024-01-01T00:00:00Z TO *].
#   _i    campo intero: usare range [1 TO 10000].
#   _b    campo booleano: valori true | false.
LUCENE_FIELDS: dict[str, str] = {
    # Identificazione
    "apiso_Identifier_s": "ID univoco del metadato",
    "apiso_ParentIdentifier_s": "ID della serie padre",
    "apiso_Type_s": "Tipo risorsa: dataset | series | service",
    "fileid": "Alias dell'ID metadato",
    # Testo descrittivo
    "apiso_Title_txt": "Titolo",
    "apiso_Abstract_txt": "Abstract / descrizione",
    "apiso_Subject_txt": "Parole chiave (array)",
    "keywords_s": "Parole chiave (flat)",
    "apiso_Lineage_txt": "Genealogia / provenienza del dato",
    # Organizzazione e contatti
    "apiso_OrganizationName_txt": "Enti citati nel metadato, compreso il contatto di chi l'ha compilato (analizzato: la ricerca per frase è case-insensitive). Non sempre è l'ente responsabile.",
    "EnteResponsabile_s": "Ente responsabile (campo RNDT, keyword: confronto esatto e case-sensitive). Campo di --org («contiene», case-insensitive) e di --org-exact (esatto).",
    "PuntoDiContatto_s": "Punto di contatto",
    "PuntoDiContattoEmail_s": "Email punto di contatto",
    "contact_organizations_s": "Organizzazioni di contatto (array)",
    # Classificazione tematica
    "apiso_TopicCategory_s": "Categoria ISO 19115 (es. planningCadastre)",
    "INSPIRETheme_s": "Tema INSPIRE come scritto nella scheda (nome italiano, inglese o codice; case-sensitive). Per filtrare usa `--inspire-theme`.",
    "OpenDataTheme_s": "Tema open data",
    "AmbitoTerritoriale_s": "Ambito: Regionale | Nazionale | Locale (anche Regional/Local in inglese; il campo manca su ~28% dei record)",
    # Date (sortable: usabili sia in range [da TO a] sia come `sort=campo:desc`)
    "apiso_Modified_dt": "dateStamp del metadato (sortable). Miglior proxy per 'ultimi aggiornati'.",
    "apiso_RevisionDate_dt": "Data revisione risorsa = ISO dateType 'revision' (sortable).",
    "apiso_CreationDate_dt": "Data creazione risorsa. Spesso null/fittizia (es. 2012-01-01): inaffidabile per sort.",
    "sys_created_dt": "Data creazione record nel catalogo (reindex).",
    "sys_modified_dt": "Istante di indicizzazione nel catalogo (sortable, ma poco informativa). È il campo top-level `updated` del JSON grezzo dell'API; negli output openrndt si chiama `indexed`.",
    # Accesso e licenze
    "apiso_AccessConstraints_s": "Vincoli di accesso / licenza (es. CC BY 4.0)",
    "apiso_OtherConstraints_s": "Altri vincoli",
    "apiso_Classification_s": "Classificazione (es. unclassified)",
    "isOpendata": "Licenza open data (stringa, es. 'CC BY 4.0'). Se non è vuoto la scheda è open data: per filtrare usa `--open`.",
    # Formato e qualità
    "apiso_Format_s": "Formati disponibili (es. GML, Shapefile, GeoTIFF)",
    "apiso_Denominator_i": "Denominatore scala (intero, usare range [min TO max])",
    "apiso_CRS": "Sistema di riferimento (es. EPSG:4326)",
    "apiso_Degree_b": "Conformità INSPIRE: true | false",
}


# Temi INSPIRE: codice e nomi dal registro ufficiale
# (https://inspire.ec.europa.eu/theme/theme.it.json e theme.en.json, letti il 2026-11-08).
INSPIRE_THEMES: dict[str, dict[str, str]] = {
    "ac": {"it": "Condizioni atmosferiche", "en": "Atmospheric conditions"},
    "ad": {"it": "Indirizzi", "en": "Addresses"},
    "af": {"it": "Impianti agricoli e di acquacoltura", "en": "Agricultural and aquaculture facilities"},
    "am": {
        "it": "Zone sottoposte a gestione/limitazioni/regolamentazione e unità con obbligo di comunicare dati",
        "en": "Area management/restriction/regulation zones and reporting units",
    },
    "au": {"it": "Unità amministrative", "en": "Administrative units"},
    "br": {"it": "Regioni biogeografiche", "en": "Bio-geographical regions"},
    "bu": {"it": "Edifici", "en": "Buildings"},
    "cp": {"it": "Parcelle catastali", "en": "Cadastral parcels"},
    "ef": {"it": "Impianti di monitoraggio ambientale", "en": "Environmental monitoring facilities"},
    "el": {"it": "Elevazione", "en": "Elevation"},
    "er": {"it": "Risorse energetiche", "en": "Energy resources"},
    "ge": {"it": "Geologia", "en": "Geology"},
    "gg": {"it": "Sistemi di griglie geografiche", "en": "Geographical grid systems"},
    "gn": {"it": "Nomi geografici", "en": "Geographical names"},
    "hb": {"it": "Habitat e biotopi", "en": "Habitats and biotopes"},
    "hh": {"it": "Salute umana e sicurezza", "en": "Human health and safety"},
    "hy": {"it": "Idrografia", "en": "Hydrography"},
    "lc": {"it": "Copertura del suolo", "en": "Land cover"},
    "lu": {"it": "Utilizzo del territorio", "en": "Land use"},
    "mf": {"it": "Elementi geografici meteorologici", "en": "Meteorological geographical features"},
    "mr": {"it": "Risorse minerarie", "en": "Mineral resources"},
    "nz": {"it": "Zone a rischio naturale", "en": "Natural risk zones"},
    "of": {"it": "Elementi geografici oceanografici", "en": "Oceanographic geographical features"},
    "oi": {"it": "Orto immagini", "en": "Orthoimagery"},
    "pd": {"it": "Distribuzione della popolazione — demografia", "en": "Population distribution — demography"},
    "pf": {"it": "Produzione e impianti industriali", "en": "Production and industrial facilities"},
    "ps": {"it": "Siti protetti", "en": "Protected sites"},
    "rs": {"it": "Sistemi di coordinate", "en": "Coordinate reference systems"},
    "sd": {"it": "Distribuzione delle specie", "en": "Species distribution"},
    "so": {"it": "Suolo", "en": "Soil"},
    "sr": {"it": "Regioni marine", "en": "Sea regions"},
    "su": {"it": "Unità statistiche", "en": "Statistical units"},
    "tn": {"it": "Reti di trasporto", "en": "Transport networks"},
    "us": {"it": "Servizi di pubblica utilità e servizi amministrativi", "en": "Utility and governmental services"},
}

# Altre grafie dello stesso tema presenti in `INSPIRETheme_s`, oltre a nome
# italiano, nome inglese e codice (scansione di tutte le schede, 2026-11-08).
# Il campo distingue maiuscole e minuscole e non è un elenco controllato.
INSPIRE_VARIANTS: dict[str, tuple[str, ...]] = {
    "am": ("Zone sottoposte a gestione/limitazioni/regolamentazione\xa0 e unità con obbligo di comunicare dati",),
    "hy": ("idrografia",),
    "oi": ("Ortoimmagini",),
    "pd": ("Distribuzione della popolazione - demografia",),
}

# I 9 cluster tematici INSPIRE, nei raggruppamenti di https://www.dati.gov.it/geodati.
INSPIRE_CLUSTERS: dict[str, dict[str, Any]] = {
    "biodiversita": {"nome": "Biodiversità e Aree sottoposte a gestione", "temi": ["sd", "hb", "br", "ps", "am"]},
    "copertura-uso-suolo": {"nome": "Copertura del suolo e Utilizzo del Territorio", "temi": ["lc", "lu"]},
    "dati-di-base": {"nome": "Dati di base topografici e catastali", "temi": ["bu", "hy", "ad", "gn", "cp", "tn", "au"]},
    "elevazione-orto": {"nome": "Elevazione, Orto immagini, Sistemi di Riferimento, Griglie geografiche", "temi": ["el", "oi", "rs", "gg"]},
    "impianti-servizi": {"nome": "Impianti e Servizi di pubblica utilità", "temi": ["af", "pf", "us"]},
    "mare-atmosfera": {"nome": "Mare e Atmosfera", "temi": ["ac", "mf", "of", "sr"]},
    "monitoraggio": {"nome": "Monitoraggio e Osservazioni ambientali", "temi": ["ef"]},
    "scienze-terra": {"nome": "Scienze della Terra", "temi": ["ge", "er", "mr", "so", "nz"]},
    "statistica": {"nome": "Statistica", "temi": ["pd", "hh", "su"]},
}


def inspire_tree() -> list[dict[str, Any]]:
    """Albero offline dei cluster INSPIRE con i loro temi."""
    return [
        {
            "cluster": slug,
            "nome": cluster["nome"],
            "temi": [{"codice": code, **INSPIRE_THEMES[code]} for code in cluster["temi"]],
        }
        for slug, cluster in INSPIRE_CLUSTERS.items()
    ]


def codelist_payload() -> dict[str, dict[str, str]]:
    """Payload completo restituito da `openrndt discover --format json`."""
    return {
        "data_categories": DATA_CATEGORIES,
        "sort_values": SORT_VALUES,
        "output_formats": OUTPUT_FORMATS,
        "search_params": SEARCH_PARAMS,
        "lucene_fields": LUCENE_FIELDS,
    }
