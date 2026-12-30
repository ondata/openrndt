---
type: CLI Command
title: openrndt resources
description: Estrae endpoint WMS/WFS/download da un metadato RNDT e ne verifica la raggiungibilità HTTP.
tags: [cli, resources, ogc]
timestamp: 2026-08-09T00:00:00Z
---

Recupera il metadato con [get](/cli/get.md), estrae le risorse fruibili dai campi `links`, `_source.links_s`, `_source.webServices_s` e opzionalmente testa ogni URL con una richiesta HTTP.

# Opzioni

| Opzione | Significato |
|---------|-------------|
| `ITEM_ID` (argomento) | ID del metadato (es. `age:D_E973_MARSAGLIA`). |
| `--check/--no-check` | Verifica (default `--check`) o salta (`--no-check`) il test HTTP degli endpoint estratti. |
| `--layers` | Legge le GetCapabilities di ogni WMS e WMTS e la descrizione di ogni ArcGIS REST e aggiunge `layers`: un elemento per layer con nome, con `geolibre_url` che apre GeoLibre web con quel layer già sulla mappa. Sostituisce `--check` (le capabilities dicono già se il servizio risponde). In `table`/`csv` le righe sono i layer. |
| `--probe record\|all\|none` | Solo con `--layers`: GetMap di prova sui layer WMS e ArcGIS, esito in `getmap` e `getmap_error`. `record` prova i layer della scheda (senza `--probe` vale `record`, ma si ferma oltre 20 layer per servizio), `all` tutti i layer dei suoi servizi, `none` nessuno. Senza `--layers` o con un altro valore: exit 2. |

# Layer (`--layers`)

Ogni elemento di `layers` ha `service` (base del servizio), `kind` (`wms`, `wmts` o `arcgis`), `name`, `title`, `crs`, `tile_url` (solo WMTS), `cors`, `geolibre_url`, `note`, `error`, `getmap`, `getmap_error` (vedi sotto). Il link usa `rndtLayer=<id>~wms~<nome>` del plugin openrndt-geolibre (dalla 0.3.5, issue #30) o `~wmts~<nome>` (dalla 0.5.0, CLI 3.12.0). Le regole ricalcano quelle del plugin, perché un link che il plugin non sa seguire fallirebbe senza avvisi:

- Un servizio per base URL, nell'ordine della scheda: si tolgono solo i parametri di operazione (`SERVICE`, `REQUEST`, `LAYERS`, …), `?map=` di MapServer resta, e `http`/`https` dello stesso indirizzo contano una volta.
- `crs` è il sistema in cui GeoLibre web chiederebbe il layer: EPSG:3857 se c'è, altrimenti uno geografico (4326, 4258, 6706, CRS:84 solo in 1.3.0), altrimenti il primo `EPSG:n`. Senza nessuno di questi `geolibre_url` è `null`, con una nota. Se un layer del servizio non dichiara EPSG:3857, una GetMap di prova in EPSG:3857 (64x64 px, 4 km al centro della bbox del primo layer non di gruppo, `Origin: https://web.geolibre.app`) dice se il server lo disegna lo stesso, come `prepareWms` del plugin: se risponde con un'immagine 64x64 e CORS, tutti i layer del servizio hanno `crs` EPSG:3857 e la nota «EPSG:3857 non dichiarato, ma il server lo disegna». Succede spesso: ArcGIS della Lombardia (solo 32632), della Sicilia (solo 25833), di ARPA Piemonte, GeoServer della Bassa Romagna (solo 25832), 2026-11-02. L'immagine fissa 500x500 del catasto AdE non vale.
- Un nome già visto in un servizio precedente della scheda ha `geolibre_url` `null`: il plugin usa il primo servizio che lo elenca.
- Se la scheda dichiara lo stesso servizio in `http://` e in `https://` si usa `https://`. Un servizio solo in `http://` ha il link, con una nota: su web.geolibre.app (https) il browser può non mostrarlo.
- `cors` dei WMS viene dal GetCapabilities, letto con `Origin: https://web.geolibre.app`: GeoLibre web legge capabilities e tile col fetch del browser, quindi senza `Access-Control-Allow-Origin` (`*` o l'origine di GeoLibre) `geolibre_url` è `null`, con la nota, e la GetMap di prova non parte (prima di questa modifica, 2026-11-02, il CORS dei WMS non si controllava).
- GeoServer pubblica lo stesso workspace a `…/ows` e a `…/wms`: se la scheda li elenca entrambi sono due servizi, e i layer del secondo risultano «nome già in un servizio precedente» con `geolibre_url` `null`. Non sono layer inutilizzabili: il link del primo servizio vale per tutti e due.
- Un servizio che non risponde, o risponde con un'eccezione OGC o XML non valido, dà una riga con `name` `null` ed `error`.
- Le capabilities si scaricano con le stesse protezioni di `--check` (host non pubblici bloccati, anche dopo un redirect), fino a 10 MB.
- Prima i WMS, poi i WMTS: un nome già visto in un WMS della scheda vale per quello (il Veneto pubblica gli stessi layer in WMS e WMTS).
- Un servizio è WMTS se lo dice l'URL (`/wmts` nel path o `SERVICE=WMTS`), anche quando la scheda dichiara altro: le ortofoto AGEA hanno `url_type_s` «ImageServer» su `…/ImageServer/WMTS?`.
- WMTS (porting di `src/rndt/wmts.ts` del plugin 0.5.0): GeoLibre web disegna solo un template `{z}/{x}/{y}`, quindi solo una griglia Web Mercator (EPSG:3857, 900913, 102100) con tile da 256 px, angolo -20037508,34, scale 559082264,03/2^z e id delle matrici «prefisso + zoom» (`0`, `EPSG:900913:0`). Prima `GoogleMapsCompatible`. Id con lo zero davanti (`00`, `01`, MapProxy di Bolzano) o con nomi danno la nota «livelli che GeoLibre non sa indirizzare»; un layer solo in sistemi nazionali dà la nota con i sistemi offerti. `tile_url` è il template RESTful (`ResourceURL`) o, se manca, il GetTile KVP; un indirizzo dichiarato in `http://` sullo stesso host delle capabilities lette in https torna https (GeoWebCache del Veneto).
- WMTS e CORS: le tile le scarica il browser, quindi per ogni servizio si scarica una tile di prova (del layer voluto o del primo disegnabile) con `Origin: https://web.geolibre.app`. `cors` `true` → link; `false` → nota «senza CORS»; `null` → la tile non risponde, con la causa nella nota.
- ArcGIS REST (`~arcgis~`, #33): vedi sotto.

# ArcGIS REST (issue #33)

I servizi `…/rest/services/…/MapServer`, `ImageServer` e `FeatureServer` si riconoscono dall'URL, non dal tipo dichiarato; `…/MapServer/3` è il servizio più il layer 3, `…/MapServer/WMSServer` e `…/WMTS` restano servizi OGC. Si legge `?f=json` con `Origin: https://web.geolibre.app`, https prima di http. Senza `Origin` molti server ArcGIS non mandano l'intestazione CORS, pur avendola.

- `kind` è `arcgis`, `name` l'id numerico del layer (è quello che va nel link), `title` il suo nome. I gruppi restano fuori. Un ImageServer è un solo layer, `0`.
- Il `geolibre_url` c'è se il servizio dà immagini, ha il CORS e un'immagine di prova in EPSG:3857 (un layer, 64x64 px) torna con il CORS. Altrimenti `note` dice perché. Un FeatureServer dà elementi e non immagini: nessun link.
- Il link porta scheda, tipo e nome del layer, non l'indirizzo del servizio, e il plugin apre il primo servizio che ha quel nome. Se due servizi ArcGIS della scheda che disegnano hanno lo stesso id, nessuno dei due ha il link. È raro: 2 schede su 240 hanno due servizi.
- ArcGIS risponde ai suoi errori con HTTP 200 e un JSON: finiscono in `error` («errore ArcGIS 499» è un servizio che chiede un accesso).

Misure del 2026-12-30: 1.583 schede hanno un indirizzo ArcGIS REST; in un campione di 240, 97 hanno solo quello. Tutti i 36 MapServer letti hanno il CORS e disegnano in EPSG:3857. Su 15 schede solo ArcGIS, 10 hanno i link, 4 hanno solo FeatureServer e 1 un server che non esiste più.

# GetMap di prova (`--probe`, issue #31)

Le capabilities dicono che un servizio risponde, non che disegna i suoi layer. Con `--layers`, per ogni layer WMS provato parte una GetMap da 64x64 px al centro della bbox del layer (per ArcGIS un `export` al centro del servizio), senza `Origin` (è un controllo di salute, non di GeoLibre). L'esito va in `getmap`:

- `ok`: torna un'immagine, anche vuota. Una tile vuota non è un errore.
- `server-error`: torna un'eccezione OGC (`getmap_error` ne riporta il testo, fino a 300 caratteri), un HTTP >= 400, una risposta vuota o un contenuto che non è un'immagine.
- `no-response`: timeout o errore di rete (`getmap_error` è il tipo di errore).
- `null`: layer non provato. Con `getmap_error` valorizzato, il motivo: il server ha rifiutato CRS o formato della richiesta di prova (`InvalidCRS`, `InvalidSRS`, `InvalidFormat`), oppure, con `record`, nessun layer del servizio corrisponde alla scheda, oppure i layer da provare sono troppi (sotto).

Quali layer prova `record`: quelli nominati negli URL della scheda (`LAYERS=`…, `/MapServer/3`); altrimenti, per una scheda di tipo `service`, tutti; altrimenti l'unico layer non di gruppo; altrimenti quello col titolo più vicino a quello della scheda. La scheda di servizio prova tutto perché il titolo inganna: «Ortofoto a colori alluvione Messina - Ottobre 2009» ha 6 parole in comune con il layer delle date di volo e 3 con quello dell'ortofoto.

Le prove sono in sequenza, e su un servizio con centinaia di layer durano a lungo. Per questo, senza `--probe`, un servizio con più di 20 layer da provare non viene provato: `getmap` resta `null`, `getmap_error` e un avviso su stderr dicono quanti sono. `--probe record` (o `all`) li prova tutti, `--probe none` toglie l'avviso. Nessuna domanda interattiva, che bloccherebbe script e agenti. La soglia viene da un campione di schede di servizio (2026-12-30): dei 55 servizi WMS con capabilities leggibili, su 80 provati, 41 hanno al massimo 20 layer, 9 più di 50, uno 1.129.

La scala conta. Molti layer si disegnano solo dentro `MinScaleDenominator`/`MaxScaleDenominator` (in WMS 1.1.1 `ScaleHint`, diagonale del pixel in metri): fuori scala il server restituisce un'immagine vuota senza leggere i dati, e un layer rotto risulterebbe `ok`. La prova usa la media geometrica dei due limiti, metà del massimo o il doppio del minimo, altrimenti 1:25.000. Il layer ortofoto di Messina ha massimo 1:100.000: la GetMap di prova in EPSG:3857 usata sopra per decidere il `crs` (4 km, circa 1:223.000, la stessa del plugin) non lo vedrebbe mai rotto. CRS della prova: EPSG:3857 se il layer lo dichiara o non dichiara un CRS geografico, altrimenti quello geografico (in 1.3.0 gli EPSG geografici in ordine lat, lon).

Il caso della issue, servizio PCN di Messina: il 2026-10-09 ogni tile z14 del layer ortofoto rispondeva `msShapefileOpen(): Unable to access file`. Il 2026-11-26 le 72 tile z14 della zona e la GetMap di prova rispondono con un'immagine; l'eccezione resta solo con richieste deformate (riquadro e immagine di proporzioni diverse), che la prova non fa. Il 2026-12-30 il guasto è tornato, e la stessa richiesta ripetuta tre volte alle due scale lo mostra: la prova dentro i limiti del layer dà `msShapefileOpen()`, quella da 4 km un PNG vuoto di 96 byte. I test usano le risposte di ottobre.

Prova su undici schede di server diversi (2026-11-26; MapServer, GeoServer, ArcGIS, catasto AdE in EPSG:6706 con assi lat, lon): nessun falso errore. L'unico `server-error` è l'ortofoto 2015 della Lombardia (ArcGIS ImageServer): `200 application/octet-stream` con 0 byte a ogni GetMap, in 1.3.0 e 1.1.1, in EPSG:32632, 3857 e CRS:84, png e jpeg. Il 2026-11-02 lo stesso servizio disegnava in EPSG:3857.

# Examples

```bash
# Estrazione + verifica endpoint (default)
openrndt resources age:D_E973_MARSAGLIA

# Solo estrazione URL, senza check HTTP
openrndt resources age:D_E973_MARSAGLIA --no-check

# Layer dei WMS, ognuno con il suo geolibre_url
openrndt resources r_emiro:2022-03-11T113115 --layers | jq -r '.layers[] | "\(.name)\t\(.geolibre_url)"'

# Quali layer di tutti i servizi della scheda non si disegnano
openrndt resources m_amte:299FN3:0119183f-e838-4784-996f-41ba0a8763ba --layers --probe all | jq -r '.layers[] | select(.getmap != "ok") | "\(.name)\t\(.getmap)\t\(.getmap_error)"'

# Ortofoto AGEA 2022: WMTS in GoogleMapsCompatible, con il template delle tile
openrndt resources agea:OI:ORTOIMMAGINI:m004 --layers | jq -r '.layers[] | .tile_url, .geolibre_url'
```

# Comportamento ed errori

- Formati supportati: `json` (default), `table`, `csv`, `compact`.
- ID inesistente → messaggio leggibile, exit 1.
- Errori di rete nei check delle singole risorse non interrompono il comando: la riga è marcata con `ok=false` e campo `error`.
- Il check è un probe leggero: `HEAD`, con fallback a `GET` in streaming su **qualunque** `4xx`/`5xx`. I body non vengono mai scaricati. Il fallback serve perché molti WMS/WFS reali rifiutano `HEAD` con `403`/`405`/`500` pur rispondendo `200` a `GET`: il campo `method` dice quale richiesta ha prodotto il risultato finale.
- I redirect vengono seguiti fino a 3, solo se ogni destinazione supera la stessa validazione dell'URL iniziale (evita che un record del catalogo faccia probare reti interne): un `3xx` verso un host non pubblico si ferma con `error=redirect-blocked:<motivo>`. Se c'è stato un redirect la riga riporta `redirected`, `redirect_count` e `redirect_url` (prima destinazione). `ok=true` significa risposta finale `2xx`.
- Vengono bloccati prima del probe gli URL con schema diverso da `http`/`https` e gli host che non sono indirizzi pubblici globalmente instradabili — per IP literal o per risoluzione DNS: loopback, link-local, private, reserved, multicast, unspecified e ogni altro range special-purpose (es. CGNAT `100.64.0.0/10`). Un hostname non risolvibile è bloccato anch'esso, perché non validabile. La riga riporta `error=url-blocked:<motivo>`.
