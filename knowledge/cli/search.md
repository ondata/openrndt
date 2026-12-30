---
type: CLI Command
title: openrndt search
description: Cerca metadati nel RNDT con testo Lucene, bbox, categoria ISO 19115, intervalli temporali e ordinamento.
tags: [cli, search, lucene]
timestamp: 2026-10-04T00:00:00Z
---

Interroga l'endpoint [/rest/metadata/search](/api/rndt-rest-api.md) del RNDT.

# Opzioni

| Opzione | Significato |
|---------|-------------|
| `--q`, `-q` | Testo di ricerca. Le parole di testo libero sono unite in **AND** (vedi `--q-mode`). Una `q` con sintassi Lucene passa intatta, e lì l'API usa l'**OR implicito** fra termini separati da spazio: per restringere scrivere `AND`. Sintassi riconosciuta: `-termine`, `"frase"`, wildcard `*`/`?`, `campo:valore`, range su `_dt`/`_i`). |
| `--q-mode` | Come la CLI costruisce la clausola testo: `all` (default) unisce le parole in AND con escape dei caratteri speciali Lucene, tenendo le wildcard `*`/`?`; `any` le unisce in OR (il comportamento dell'API fino alla 3.3.1); `lucene` passa la `q` intatta. In `all` e `any` una `q` che contiene `:`, virgolette, parentesi, `AND`/`OR`/`NOT`, un `-`/`+` a inizio parola, fuzzy (`termine~1`) o boost (`termine^2`) passa comunque intatta. In `all` e `any` le parole senza lettere né cifre (il ` - ` di un titolo incollato, `–`, `/`) sono scartate: in AND diventavano un termine che nessuna scheda contiene e azzeravano la ricerca (#32); una `q` fatta solo di questi segni è un errore. Un valore di `--q-mode` non valido è un errore anche senza `--q`. Motivo: con l'OR dell'API `copertura del suolo` trovava 23.820 record, l'intero catalogo; in AND ne trova 1.415 ([known-issues](/api/known-issues.md)). |
| `--bbox` | Bounding box WGS84 `xmin,ymin,xmax,ymax`, semantica *overlaps*. Validata prima della chiamata: quattro valori numerici, longitudini in -180..180, latitudini in -90..90, `xmin < xmax`, `ymin < ymax`. Una bbox malformata esce con codice 2 e non interroga l'API, che la ignorerebbe restituendo il catalogo intero. |
| `--bbox-crs` | CRS esplicito della bbox. Supportati: `EPSG:4326` (default implicito), `CRS:84`, `WGS84`. |
| `--org` | Ente responsabile (`EnteResponsabile_s`) che contiene il testo, senza distinzione di maiuscole: un'espressione regolare Lucene, `regione piemonte` → `/.*[rR][eE][gG]….*/`, lo stesso filtro del plugin openrndt-geolibre. Trova anche «Regione Piemonte - A1601B - …». Fino alla 3.6.0 cercava la frase su `apiso_OrganizationName_txt`, che contiene anche il contatto del metadato, e perdeva record (#23). Le sigle non funzionano, perché l'ente è scritto per esteso: `--org arpae` dà 0. In AND con gli altri filtri. Su zero risultati la CLI fa una query esplorativa sul campo del contatto, dove ci sono anche le sigle, e stampa i nomi di ente responsabile che somigliano a quello cercato, rilanciabili con `--org`. Se `--org` da solo trova zero ma il nome compare fra gli enti citati nel metadato (chi lo compila o lo distribuisce, come CSI Piemonte per la Regione, o una sigla), l'avviso dà il numero di schede e la query `--q 'apiso_OrganizationName_txt:"…"'` per trovarle. |
| `--org-exact` | Ente responsabile in forma esatta e case-sensitive su `EnteResponsabile_s`, lo stesso campo di `--org`. Alternativo a `--org`. |
| `--ipa` | Codice IPA dell'ente titolare, il prefisso dell'id (`apiso_Identifier_s`), senza distinzione di maiuscole: `r_sardeg` → `apiso_Identifier_s:/[rR]_[sS]…:.*/`, 766 schede, perché nel catalogo il prefisso è sia `R_SARDEG` sia `r_sardeg`. Più codici separati da virgola, in OR. In AND con gli altri filtri, `--org` compreso. Trova anche le schede senza `EnteResponsabile_s` (192 nel catalogo) e tiene insieme le grafie del nome. Un codice con caratteri diversi da lettere, cifre e `_` esce con codice 2. Non trova le 11 schede ARPAV il cui id non ha i due punti (`arpa_ve_TRIX2008`, `c0507261_RPercNicoMais`, …): `--ipa arpa_ve` ne trova 245, `--org` anche quelle. I codici: `discover --what ipa`. Su zero risultati di `--org` l'avviso propone i codici del vocabolario che contengono il testo (`--org arpae` → `--ipa arpa`); se nel vocabolario non ce ne sono, gli enti dell'anagrafica IPA senza schede nel RNDT (`--org "comune di palermo"` → «nell'Indice PA ma senza schede nel RNDT: c_g273 (Comune di Palermo)», #44). Nel link GeoLibre diventa `rndtIpa`, con gli stessi codici (plugin 0.3.11, #42). |
| `--data-category`, `-c` | Una o più categorie ISO 19115 separate da virgola (es. `planningCadastre`). Tradotta internamente in `keywords_s:VAL` perché il parametro ufficiale `dataCategory` [non filtra](/api/known-issues.md). |
| `--inspire-theme` | Uno o più temi INSPIRE, per codice o nome italiano o inglese, separati da virgola (es. `hy,ps`), in OR. La clausola su `INSPIRETheme_s` contiene tutte le forme del tema presenti nel catalogo: nome italiano, inglese, codice e altre grafie ([perché](/api/known-issues.md)). Solo dataset e serie: i servizi non hanno il tema. Valore sconosciuto → exit 2. |
| `--inspire-cluster` | Uno o più dei 9 cluster di temi (es. `mare-atmosfera`), separati da virgola, in OR. In AND con `--inspire-theme` e gli altri filtri. Elenco: [`discover --what inspire_themes`](/cli/discover.md). |
| `--open` | Solo le schede dichiarate open data: `isOpendata` non vuoto (`_exists_:isOpendata`), la regola indicata da AgID nella pagina delle API dal 6 novembre 2026 e la stessa del campo `open` negli output. 16.885 schede su 24.089 (2026-12-30). Chi dichiara la licenza solo nei vincoli d'uso resta fuori. Nel link GeoLibre diventa `rndtOpen=1`. Dalla 3.18.0. |
| `--time` | Intervallo temporale della risorsa `yyyy-mm-dd/yyyy-mm-dd`. |
| `--modified` | Intervallo di modifica del record nel catalogo (diverso da `--time`). |
| `--updated-from` / `--updated-to` | Intervallo data aggiornamento metadato (campo `apiso_Modified_dt`) in formato `yyyy-mm-dd`. |
| `--published-from` / `--published-to` | Intervallo data pubblicazione (campo `apiso_PublicationDate_dt`) in formato `yyyy-mm-dd`. |
| `--sort` | `campo:asc\|desc` su campo sortable, es. `apiso_Modified_dt:desc`. `title:asc\|desc` per titolo; `relevance` è l'ordine predefinito. I valori `dateDescending`/`dateAscending`, tolti dalla pagina ufficiale, [NON ordinano](/api/known-issues.md). |
| `--start` | Indice 1-based del primo record (default 1). |
| `--num`, `-n` | Numero massimo di record (default 10, max 5000). |
| `--id` | Filtra per ID metadato specifico. |
| `--profile` | Preset colonne per output `table`/`csv`: `default`, `gis` (campi essenziali) o `qgis` (URL servizi + bbox in colonne separate). Se `--format` non è indicato, l'output passa da solo a `table`; con `--format json` o `compact` espliciti il preset non si applica e la CLI avvisa su stderr. |

# Examples

```bash
# Ricerca semplice, output JSON
openrndt search -q "uso del suolo" -n 5

# Scrematura a basso costo di token per un agente (NDJSON)
openrndt --format compact search -c planningCadastre -n 50

# Ultimi metadati aggiornati in una bbox (area Bologna)
openrndt search --bbox 11.2,44.4,11.5,44.6 --sort apiso_Modified_dt:desc -n 10

# Ricerca con data aggiornamento e pubblicazione
openrndt search --q "catasto" --updated-from 2024-01-01 --published-from 2020-01-01 -n 20

# Profilo GIS per lettura umana (senza --format esce già in tabella)
openrndt search --q "catasto" --profile gis -n 20

# Profilo QGIS per CSV pronto a join/uso in plugin o script
openrndt --format csv search --q "catasto" --profile qgis -n 20

# Cosa pubblica un ente
openrndt search --org "comune di torino" -n 20

# Query Lucene su campo specifico
openrndt search -q 'apiso_OrganizationName_txt:ispra' --open
```

# Campi data negli output

Con `--format table` ogni scheda sta su una riga e l'id resta intero, per poterlo copiare (#61): `title`, `org` e `license` si accorciano con `…`, `updated` perde l'ora, `author` e `bbox` escono. Se il terminale è stretto escono, nell'ordine, `license`, `org` e `updated`, e la didascalia dice quali; se nemmeno così un id ci sta, la tabella esce dal terminale. I profili `gis` e `qgis`, `csv` e `compact` tengono tutte le colonne.

Negli output `table`, `csv` e `compact`:

- `updated` = `_source.apiso_Modified_dt`, la data della **scheda di metadato**: lo stesso campo su cui filtrano `--updated-from`/`--updated-to` e l'unico valorizzato sul 100% del catalogo;
- `indexed` = `_source.sys_modified_dt`, l'istante di **indicizzazione nel catalogo**: è il valore che l'API espone come campo top-level `updated`, raggruppato per batch di reindicizzazione.

Con `--format json` l'output è il payload grezzo dell'API e vale la convenzione dell'API: `updated` top-level è l'indicizzazione. La CLI lo ricorda su stderr quando la ricerca usa un filtro o un ordinamento sulle date.

# Link a GeoLibre

Dalla 3.5.0 ogni record porta `geolibre_url`, subito dopo `url`: `https://web.geolibre.app/?plugin=openrndt-geolibre&rndt=<id>`, con l'id codificato per l'URL (`:` → `%3A`). Apre il record in GeoLibre web dentro il plugin [openrndt-geolibre](https://github.com/ondata/openrndt-geolibre), e a chi non ha il plugin GeoLibre lo propone con «Trust and load». È in `compact`, `csv`, nei profili `gis` e `qgis`, e anche nel JSON grezzo, aggiunto a ogni risultato. In `table` esce, come `url`. Funziona su web.geolibre.app, non ancora in GeoLibre Desktop 3.2.0 né con `layout=viewer` (opengeos/GeoLibre#2898). Lo costruisce una sola funzione, `geolibre_url()` in `search.py`, usata anche da [get](/cli/get.md) e [footprints](/cli/footprints.md).

Il link alla ricerca intera (#27) apre lo stesso `search` nel plugin, con i footprint sulla mappa. `--geolibre-link` stampa solo l'indirizzo, in ogni formato; con `--format json` c'è l'oggetto `geolibre_search` subito dopo `total`, `{"url", "untranslated", "notes"}`. Sono le due sole chiavi che la CLI aggiunge al payload dell'API. `untranslated` sono i filtri che il plugin non ha (`time`, `modified`, un `sort` diverso da `title:asc|desc` e `apiso_Modified_dt:asc|desc`, le date di pubblicazione quando ci sono anche quelle della scheda), `notes` le differenze su quelli tradotti (`--org-exact` è un «contiene» nel plugin). Un ente con una virgola va in `rndtOrg` tra virgolette doppie, che il plugin dalla 0.3.9 legge come un nome solo (#40); `--ipa` va in `rndtIpa` (#42). Su stderr come «Non applicati nel link» e «Nota sul link». Senza `--bbox` il link porta `rndtView`, il riquadro dei risultati della pagina. Lo costruisce `geolibre_search_url()` in `search.py`, il riquadro `results_bbox()`. Verificato il 2026-10-10 su cinque ricerche, plugin 0.3.8: stesso numero di schede nella CLI e nel pannello. Tabella di traduzione completa nella skill, `references/browser-links.md`.

# Comportamento ed errori

- 0 risultati con `--format` tabellare → avviso su stderr, exit 0.
- Parametri fuori range (`--num` > 5000, `--start` < 1) → messaggio leggibile, exit 2.
- Errore HTTP o di rete → messaggio self-contained su stderr, exit 1. Vedi [gestione errori](/conventions/error-handling.md).

Il passo successivo tipico è [get](/cli/get.md) sull'`id` scelto.
