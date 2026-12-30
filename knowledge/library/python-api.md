---
type: Python API
title: API pubblica della libreria openrndt
description: Funzioni ed eccezioni esportate da `import openrndt` per uso programmatico.
tags: [libreria, python, api]
timestamp: 2026-07-17T00:00:00Z
---

Tutto ciò che la [CLI](/cli/index.md) fa è disponibile anche come libreria. Export pubblici (`openrndt.__all__`): `search`, `inspire_tree`, `ipa_clause`, `ipa_vocabulary`, `ipa_vocabulary_date`, `find_ipa`, `compact_results`, `record_dates`, `record_license`, `record_org`, `record_url`, `organization_names`, `get_item`, `get_item_xml`, `get_item_html`, `ItemNotFoundError`, `main`, `__version__`.

# Schema

| Simbolo | Firma / significato |
|---------|---------------------|
| `search(*, q, q_mode="all", bbox, bbox_crs, org, org_exact, ipa, data_category, inspire_theme, inspire_cluster, open_data, time, modified, updated_from, updated_to, published_from, published_to, sort, start=1, num=10, fmt="json", item_id=None)` | Ricerca su `/rest/metadata/search`. Ritorna `dict` se `fmt` è `json`/`json-source`, altrimenti `str` col body grezzo (XML, CSV, KML, …). |
| `get_item(item_id)` | `dict` Elasticsearch del metadato (`_source` + flag). |
| `get_item_xml(item_id)` | `str` XML ISO 19139. |
| `get_item_html(item_id)` | `str` HTML. |
| `ItemNotFoundError` | Sollevata da `get_item` se l'ID non esiste; espone `.item_id`. |
| `record_dates(result)` | In `openrndt.search`: tupla `(updated, indexed)` di un singolo risultato — `apiso_Modified_dt` e `sys_modified_dt`. |
| `organization_names(payload)` | In `openrndt.search`: nomi di ente distinti nei risultati, ordinati per frequenza. L'API ignora `facet`: è l'unico modo di scoprire come un ente è scritto in catalogo. |
| `record_org(source)` | In `openrndt.search`: l'ente del record, `EnteResponsabile_s` e solo se manca `apiso_OrganizationName_txt` (che contiene anche il contatto del metadato). È il campo `org` di `compact_results`, `item_record` e degli output della CLI, e lo stesso ente su cui filtra `org` di `search()`. |
| `record_license(source)` | In `openrndt.search`: tupla `(open, license)` da `_source`. `open` è la presenza di `isOpendata`, `license` i suoi valori diversi dai marcatori `opendata`/`open data` o, in loro assenza, i valori di `apiso_OtherConstraints_s`/`apiso_AccessConstraints_s` che nominano una licenza; non normalizzati. |
| `geolibre_search_url(*, q, q_mode, bbox, bbox_crs, org, org_exact, ipa, data_category, inspire_theme, inspire_cluster, open_data, time, modified, updated_from, updated_to, published_from, published_to, sort, item_id, view=None)` | In `openrndt.search`, esportata: indirizzo che apre in GeoLibre web la stessa ricerca di `search()`. Ritorna `{"url", "untranslated", "notes"}`: i nomi dei filtri che il plugin non ha e le differenze su quelli tradotti. `view` (`[ovest, sud, est, nord]`) diventa `rndtView` solo senza `bbox`. Plugin 0.3.8 o successivo. |
| `inspire_tree()` | In `openrndt.codelists`, esportata: albero offline dei 9 cluster INSPIRE con i 34 temi (`cluster`, `nome`, `temi` con `codice`, `it`, `en`). I valori si passano a `search(inspire_theme=, inspire_cluster=)`. |
| `ipa_clause(codes)` | In `openrndt.ipa`, esportata: clausola Lucene su `apiso_Identifier_s` per uno o più codici IPA separati da virgola, senza distinzione di maiuscole. È il filtro di `search(ipa=…)`. `ValueError` per un codice con caratteri diversi da lettere, cifre e `_`. |
| `ipa_vocabulary()`, `ipa_vocabulary_date()`, `find_ipa(text)` | In `openrndt.ipa`, esportate: il vocabolario offline dei codici IPA presenti nel RNDT (`codice`, `ipa`, `nome_ipa`, `acronimo`, `enti`, `schede`, `grafie`), la sua data di generazione, e i codici il cui codice, nome IPA, acronimo o ente contiene `text`. |
| `results_bbox(payload)` | In `openrndt.search`, esportata: riquadro `[ovest, sud, est, nord]` che contiene i `bbox` dei risultati, `None` se nessuno ne ha uno numerico. |
| `geolibre_url(item_id, layers=None)` | In `openrndt.search`, esportata: indirizzo che apre il record in GeoLibre web nel plugin openrndt-geolibre (`https://web.geolibre.app/?plugin=openrndt-geolibre&rndt=<id>`, id codificato), `None` senza id. `layers`: coppie `(tipo, nome)` con tipo `wms`, `wmts` (plugin 0.5.0) o `arcgis`, ognuna diventa `rndtLayer=<id>~<tipo>~<nome>` e il plugin (dalla 0.3.5) aggiunge quel layer alla mappa. `search()` lo aggiunge come chiave `geolibre_url` a ogni risultato; `compact_results` e `item_record` lo riportano dopo `url`. |
| `extract_resources(payload)` / `check_resources(rows, timeout=None)` | In `openrndt.resources`, esportate: risorse fruibili di un `get_item()` e loro raggiungibilità, come `resources --no-check` e `resources`. |
| `list_layers(item_id, rows, timeout=None, title=None, probe=None, record_type=None, probe_limit=None)` | In `openrndt.resources`, esportata: legge le GetCapabilities di ogni WMS e WMTS e la descrizione di ogni ArcGIS REST di `rows` (da `extract_resources`) e restituisce un dict per layer con nome: `service`, `kind`, `name`, `title`, `crs`, `tile_url`, `cors`, `geolibre_url`, `note`, `error`, `getmap`, `getmap_error`. Come `resources --layers`. `title` (della scheda) sceglie il layer su cui provare il CORS. `probe` (`"record"`, `"all"`, `None`/`"none"`) fa la GetMap di prova sui layer WMS, come `--probe`; `record_type` (`apiso_Type_s`) serve a `record`; `probe_limit`: se con `record` i layer da provare in un servizio sono di più, nessuna prova e il numero in `getmap_error` (la CLI senza `--probe` usa 20). Di default nessuna prova: `geolibre_map_url` non rallenta. `ValueError` per un `probe` sconosciuto. |
| `parse_arcgis_url(url)` / `parse_arcgis_service(info, kind)` / `arcgis_check_url(service, info, layer)` | In `openrndt.resources`, esportate: i pezzi ArcGIS REST di `list_layers`. La prima dà `{"service", "type", "layer"}` o `None`; la seconda, dal JSON di `?f=json`, `layers`, `draws`, `extent` e `wkid`, con `ValueError` se è un errore ArcGIS; la terza l'immagine di prova di un layer. |
| `wms_getmap_check_url(base, version, layer)` / `probe_wms_layer(url, timeout=None)` | In `openrndt.resources`, esportate: la GetMap di prova di un layer di `parse_wms_capabilities` (64x64 px, scala dentro i suoi limiti) e il suo esito `(stato, messaggio)`, con stato `ok`, `server-error`, `no-response` o `None` (non provato). |
| `geolibre_map_url(item_payload, timeout=None)` | In `openrndt.resources`, esportata: dalla busta di `get_item()`, l'indirizzo che apre GeoLibre web con il layer della scheda già sulla mappa, o `None`. Usa `list_layers` e `pick_map_layer(rows, resources, title=, record_type=)`. È `geolibre_map_url` di `get`. |
| `parse_wmts_capabilities(xml)` / `plan_wmts_layer(caps, layer)` / `web_mercator_zooms(set)` / `wmts_capabilities_url(url)` / `upgrade_to_https(url, fetched_from)` | In `openrndt.resources`: i pezzi WMTS di `list_layers`, porting di `wmts.ts` del plugin. `plan_wmts_layer` dà `{"ok": True, "set", "template", "minzoom", "maxzoom", "format"}` o `{"ok": False, "reason", "systems"}`. |
| `catalog_ids_for_fileid(fileid)` | In `openrndt.search`: gli `_id` del catalogo delle schede con quel fileid. `get_item()` e `search(item_id=…)` lo usano quando l'id non c'è. |
| `parse_wms_capabilities(xml)` / `wms_layer_crs(layer, version)` / `capabilities_url(url)` / `service_base_url(url)` | In `openrndt.resources`, esportate: i pezzi di `list_layers`. Il parser solleva `ValueError` su XML non valido e su `ServiceExceptionReport`; ogni layer ha anche `min_scale` e `max_scale` (denominatori di scala, `None` se non dichiarati). |
| `record_url(result)` | In `openrndt.search`: permalink della scheda sul portale (link `rel="alternate"`, `type="text/html"`), `None` se assente. |
| `compact_results(payload)` | In `openrndt.search`: riduce il payload di `search()` a record sintetici (`id`, `title`, `org`, `type`, `category`, `updated` = `apiso_Modified_dt`, `indexed` = `sys_modified_dt`, `open`, `license`, `url`, `geolibre_url`, `resources`). |

# Eccezioni propagate

- `ValueError` — parametri non validi (`num` > 5000, `start` < 1, `org` e `org_exact` insieme, date non ISO, `bbox` malformata: quattro valori numerici, longitudini in -180..180, latitudini in -90..90, `xmin < xmax`, `ymin < ymax`).
- `httpx.HTTPError` — include `httpx.HTTPStatusError` (risposte 4xx/5xx) e `httpx.ConnectError`/`httpx.TimeoutException` (rete).
- `json.JSONDecodeError` (sottoclasse di `ValueError`) — risposta 2xx con body non-JSON.
- `ItemNotFoundError` — solo da `get_item`.

# Examples

```python
import openrndt

payload = openrndt.search(q="uso del suolo", data_category="environment", num=5)
for r in payload["results"]:
    print(r["id"], r["title"])

# Cosa pubblica un ente, con le date separate
payload = openrndt.search(org="comune di torino", num=20)
for rec in openrndt.compact_results(payload):
    print(rec["updated"], rec["indexed"], rec["title"])

try:
    item = openrndt.get_item("age:D_E973_MARSAGLIA")
except openrndt.ItemNotFoundError as exc:
    print(f"non trovato: {exc.item_id}")
```

# Limiti noti

Il base URL è stato globale di modulo (`openrndt.config.set_base_url()` / env `OPENRNDT_BASE_URL`): non thread-safe con base URL diversi in parallelo. Vedi [architettura](/architecture.md).
