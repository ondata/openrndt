# Formati di output

`openrndt` ha due livelli di formato:

1. **Formato del comando CLI** (`--format` globale): `json` (default), `table`,
   `csv`, `compact` (NDJSON, solo per `search`).
   Controlla come la CLI stampa il risultato.
   Eccezione: `search --profile ...` senza `--format` esplicito passa da solo a
   `table`; con `--format json`/`compact` espliciti il preset non si applica e
   la CLI avvisa su stderr.
2. **Formato della risposta API** (`-f` interno, gestito automaticamente):
   `json`, `atom`, `csv`, `kml`, ecc. Non esposto direttamente nella CLI MVP —
   tutte le ricerche chiedono `json` all'API per garantire parsing affidabile.

## Quando usare ciascun formato CLI

| Scenario                                          | Formato consigliato |
|---------------------------------------------------|---------------------|
| Pipeline `\| jq`, scripting Python/Bash            | `json` (default)    |
| Scremare molti risultati a basso costo di token (agenti) | `compact`     |
| Mostrare risultati in chat all'utente             | `table` (`--profile gis` consigliato) |
| Esportare in foglio di calcolo / QGIS             | `csv` (`--profile qgis`) |
| Recuperare XML ISO 19139 per validatori INSPIRE   | `openrndt get <id> --xml` |
| Generare pagina HTML del metadato                  | `openrndt get <id> --html` |
| Estrarre/check endpoint servizi del record         | `openrndt resources <id>` |
| Portare footprint bbox in GIS                      | `openrndt footprints ... > file.geojson` |

## `compact` — NDJSON per agenti (solo `search`)

Una riga JSON per record con i soli campi ad alto segnale: `id`, `title`,
`org`, `type`, `category`, `updated` (data della scheda, `apiso_Modified_dt`),
`indexed` (indicizzazione nel catalogo, `sys_modified_dt`), `open`, `license`,
`url`, `geolibre_url`, `resources`, `email` (punto di contatto designato,
`PuntoDiContattoEmail_s`) e `download` (URL dichiarati in `url_download_s` +
`url_http_download_s`, riportati come sono).

```bash
# --open dalla 3.18.0; prima: --q "frane AND isOpendata:*"
openrndt --format compact search --q frane --open --num 30
```

- `resources` elenca i tipi di servizio/download fruibili (`WMS`, `WFS`,
  `download`, …). Se è `[]` il record non linka servizi: per i dettagli fai
  `get <id>` e guarda il suo campo `resources`, con `type` e `url` già risolti.
- `open` viene da `isOpendata`: `open=false` significa «l'ente non l'ha
  dichiarato lì», non «dato chiuso». `license` viene da `isOpendata` o, se lì
  non c'è, dai vincoli d'uso (`apiso_OtherConstraints_s`,
  `apiso_AccessConstraints_s`), non normalizzata: può essere `CC BY 4.0`, un URL
  o un intero paragrafo di disclaimer. Una scheda può avere `open=false` e
  `license` CC BY 4.0 (ortofoto AGEA, DUSAF): per il riuso conta `license`.
- `url` è il permalink della scheda sul portale: usalo per citare la fonte.
- `geolibre_url` apre lo stesso record in GeoLibre web, nel plugin openrndt-geolibre (solo web.geolibre.app, non Desktop 3.2.0 né `layout=viewer`). C'è anche nel JSON di `search`, accanto a ogni risultato. Con `--format json`, `search` porta anche l'oggetto `geolibre_search` accanto a `total`: il link alla ricerca intera, con i filtri non tradotti (vedi [`browser-links.md`](./browser-links.md)).
- In `--format table` `url` e `geolibre_url` non vengono stampate, `open` esce come `sì`/`no` e
  `license` è troncata a 60 caratteri; in `csv` e `compact` i valori sono interi. Dalla 3.19.0
  `search` mette ogni scheda su una riga con l'id intero: `title`, `org` e `license` finiscono con `…`,
  `updated` è senza ora, `author` e `bbox` non ci sono. In un terminale stretto escono anche
  `license`, `org` e `updated`, e la didascalia lo dice. I profili `gis` e `qgis` non cambiano.
- `get --format compact` (come `csv`) è rifiutato: il dettaglio non è tabellare.

## Esempi

```bash
# JSON puro su stdout, errori su stderr
openrndt --format json search --q catasto > out.json

# Tabella Rich con colonne id/title/updated/org/author/open/license/bbox (indexed e url solo nei profili gis/qgis e in compact/csv)
openrndt --format table search --q catasto --num 10

# Tabella "GIS-friendly" (il profilo implica già --format table)
openrndt search --q catasto --profile gis --num 10

# CSV con header
openrndt --format csv search --q catasto --num 50 > catasto.csv

# CSV "QGIS-ready" con URL servizi + xmin/ymin/xmax/ymax
openrndt --format csv search --q catasto --profile qgis --num 50 > catasto_qgis.csv

# Estrazione + check endpoint WMS/WFS/download
openrndt resources age:D_E973_MARSAGLIA

# Footprint bbox come poligoni GeoJSON
openrndt footprints --q catasto --num 100 > footprints.geojson

# XML ISO 19139 di un singolo metadato
openrndt get age:D_E973_MARSAGLIA --xml > meta.xml
xmllint --noout meta.xml && echo "XML valido"
```

## Convenzioni di output JSON

- Solo `stdout` viene popolato con JSON; `stderr` resta per errori.
- Nessun banner, nessun spinner, nessuna formattazione human-readable.
- La struttura rispecchia 1:1 la response RNDT
  (`/rest/metadata/search` o `/rest/metadata/item/{id}`).
