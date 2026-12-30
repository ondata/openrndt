# Vedere i risultati nel browser: i link a GeoLibre web

La CLI produce indirizzi che aprono [GeoLibre web](https://web.geolibre.app) con il plugin [openrndt-geolibre](https://github.com/ondata/openrndt-geolibre): chi li apre vede la scheda, il layer o l'intera ricerca su una mappa, senza installare nulla. Proponili quando l'utente vuole guardare i dati e non costruire una mappa da consegnare. Per un progetto `.geolibre`, una pagina `export_html` o una mappa dei footprint costruita con il server MCP di GeoLibre la guida è [`geolibre.md`](./geolibre.md).

## I link

| Cosa apre | Come si ottiene | CLI | Plugin nel registro |
|---|---|---|---|
| la scheda nel pannello, con i servizi WMS/WFS pronti da aggiungere | `geolibre_url` in `search` (JSON, `compact`, `csv`, profili `gis`/`qgis`), `get` e nelle proprietà di `footprints`; non in `--format table` | dalla 3.5.0 | qualunque |
| la scheda con il suo layer già sulla mappa, scelto dalla CLI | `geolibre_map_url` di `get` (subito dopo `geolibre_url`); `null` se la CLI non ne trova uno in quella scheda (vedi sotto) | dalla 3.12.0 | WMS dalla 0.3.5, WMTS dalla 0.5.0 |
| la scheda con un layer WMS, WMTS o ArcGIS REST già sulla mappa, a scelta | `resources <id> --layers`: un `geolibre_url` per layer in `layers[]` | WMS dalla 3.6.0, WMTS dalla 3.12.0, ArcGIS dalla 3.17.0 | WMS e ArcGIS dalla 0.3.5 (dalla 0.3.8 la mappa si apre sui layer), WMTS dalla 0.5.0 |
| la stessa ricerca di `search`, con i footprint sulla mappa | `search … --geolibre-link` stampa solo l'indirizzo; con `--format json` l'oggetto `geolibre_search` (`url`, `untranslated`, `notes`) sta accanto a `total` | dalla 3.8.0; `--ipa` e enti con la virgola dalla 3.10.0 | dalla 0.3.8; `rndtIpa` dalla 0.3.11 |

Per sapere se la CLI installata ha il terzo: `openrndt search --help | grep geolibre-link`.

```bash
openrndt search --q fiumi --bbox 9,45,10,46 --published-from 2020-01-01 --geolibre-link
# https://web.geolibre.app/?plugin=openrndt-geolibre&rndt=fiumi&rndtBbox=9,45,10,46&rndtDate=publication&rndtFrom=2020-01-01

openrndt resources r_emiro:2022-03-11T113115 --layers | jq -r '.layers[] | "\(.name)\t\(.geolibre_url)"'
```

Un `geolibre_url` di layer `null` ha una `note` che dice perché: nessun CRS che GeoLibre disegna, nome già in un altro servizio della scheda, per un WMTS nessuna griglia Web Mercator, livelli non numerati per zoom (Bolzano), tile senza CORS o, per un WMS, GetCapabilities senza CORS.

```bash
# Il link più diretto: la scheda con il suo layer sulla mappa (ortofoto AGEA 2022)
openrndt get agea:OI:ORTOIMMAGINI:m004 | jq -r .geolibre_map_url
```

`geolibre_map_url` è più severo di `--layers`: tiene solo i WMTS con CORS sulle tile e i WMS https con CORS offerti in EPSG:3857, perché il link apre la mappa in Web Mercator; se non ce ne sono, i layer immagine dei servizi ArcGIS REST (dalla 3.17.0). Un WMS che dichiara solo un sistema nazionale vale se una GetMap di prova in EPSG:3857 dice che il server lo disegna lo stesso (succede spesso: ArcGIS e GeoServer riproiettano); in `--layers` lo segnala la nota «EPSG:3857 non dichiarato, ma il server lo disegna». GeoLibre 3.5 sa disegnare la mappa in altri sistemi (anche UTM), ma va impostato a mano in Settings, e i WMTS lì non si vedono.

## Quando `geolibre_map_url` è `null`

Vuol dire che la CLI non ha trovato in *quella scheda* un layer da mettere sulla mappa. Le cause sono diverse: la scheda non ha servizi, ha solo un ArcGIS FeatureServer (elementi, non immagini) o, con una CLI precedente alla 3.17.0, un qualsiasi ArcGIS REST, il servizio non risponde o non ha CORS, oppure è una scheda di servizio con più layer e la CLI non sceglie. Spesso il servizio di un dataset ha una scheda sua, e il link sta lì.

1. **Guarda la scheda stessa**: `resources <id> --layers`. Se dei layer hanno un `geolibre_url`, il link c'è: passa al punto 4.
2. **Cerca il servizio che dichiara di servire quel dataset**, con la parte dell'id dopo i due punti:

   ```bash
   openrndt --format compact search --q-mode lucene --q 'apiso_OperatesOn_s:*09e67617-a80e-40e2-8456-30ef4fb4df8d*'
   # r_lombar:ec6587b6-3ff4-481a-94bf-ec9ffdd3224d, «Alberi monumentali - WMS»
   ```

   Se quella parte contiene spazi o altri caratteri speciali, metti `*` al loro posto: `*CARG_Foglio*204_Portomaggiore*`. I trattini vanno bene come sono. Se è corta o solo numerica può trovare altre schede: controlla titolo ed ente.
3. **Se non trova nulla**, cerca per titolo ed ente: `--ipa <codice> --q-mode lucene --q 'title:(alberi AND monumentali) AND apiso_Type_s:service'`. È una corrispondenza probabile, non dichiarata: dillo all'utente.
4. **Prendi il link dalla scheda del servizio**: `get <id del servizio>` dà `geolibre_map_url` se il layer è uno solo; se è `null`, `resources <id del servizio> --layers` dà un `geolibre_url` per layer. Un solo layer pertinente: proponilo. Più d'uno senza un criterio: mostra i `title` e chiedi.
5. **Se non c'è nessun link**, spiega il motivo (la `note` del layer, se c'è) e dai `geolibre_url`, dicendo che apre la scheda ma non mette il dato sulla mappa. Non costruire `rndtLayer` a mano.

Il collegamento non c'è sempre. Il campo è compilato in 2.531 schede di servizio su 3.065 (2026-12-30), ma su un campione di 120 il primo collegamento portava a una scheda del RNDT in 63 casi: in 46 l'indirizzo non contiene un id riconoscibile (Liguria, Comune di Torino), in 11 il dataset non è nel catalogo.

## Come si traduce la ricerca

Il link porta i filtri che il plugin ha. Gli altri il link li ignora e la CLI li elenca su stderr («Non applicati nel link»), insieme alle differenze da sapere («Nota sul link»).

| CLI | Nel link | Note |
|---|---|---|
| `--q` | `rndt` | stesse regole in `all`/`any`; una `q` con sintassi Lucene va con `rndtMode=lucene` |
| `--q-mode any`/`lucene` | `rndtMode` | |
| `--bbox` | `rndtBbox` | |
| `--org`, `--org-exact` | `rndtOrg` | nel plugin è sempre «contiene»: `--org-exact` può trovare anche varianti del nome; un nome con una virgola va tra virgolette doppie, dal plugin 0.3.9 |
| `--data-category` | `rndtKeywords` | |
| `--inspire-theme` | `rndtTheme` | un solo tema; dal plugin 0.5.3 cerca tutte le forme, come la CLI. Con più temi non passa nel link |
| `--inspire-cluster` | nessuno | non passa nel link |
| `--open` | `rndtOpen=1` | stessa regola nella CLI e nel plugin |
| `--updated-from/to` | `rndtDate=modified`, `rndtFrom`/`rndtTo` | |
| `--published-from/to` | `rndtDate=publication`, `rndtFrom`/`rndtTo` | un solo intervallo: con `--updated-*` le date di pubblicazione restano fuori |
| `--sort` | `rndtSort` | solo `title:asc`/`desc` e `apiso_Modified_dt:desc`/`asc` |
| `--id` | `rndt=<id>` | apre quella scheda, gli altri filtri non contano |
| `--ipa` | `rndtIpa` | più codici separati da virgola, maiuscole indifferenti; dal plugin 0.3.11 |
| `--time`, `--modified` | nessuno | elencati su stderr |
| `--start`, `--num` | nessuno | il link apre la prima pagina |

Senza `--bbox` il link porta `rndtView`, il riquadro dei risultati della pagina: la mappa si apre sull'area dei dati senza filtrarli.

Verificato il 2026-10-10 su cinque ricerche (testo in AND, riquadro con date di pubblicazione, ente con categoria, Lucene, testo in `any` con data della scheda e ordinamento): stesso numero di schede nella CLI e nel pannello aperto dal link, con il plugin 0.3.8. Il 2026-10-10, con il plugin 0.3.12, anche `--ipa r_sardeg` (766) e Arpae per esteso, il nome con la virgola (383).

## Limiti

- **Solo GeoLibre web.** Non GeoLibre Desktop, che non apre i link web, né `layout=viewer`, dove i plugin del registro non si aprono da link (opengeos/GeoLibre#2898).
- **La prima volta** chi apre il link deve accettare il plugin («Trust and load»).
- **Versione del plugin.** Conta quella del registro di GeoLibre, che il link installa. Con una precedente a quelle della tabella il link si apre ma non fa tutto: prima della 0.3.5 il layer non va sulla mappa, dalla 0.3.5 alla 0.3.7 il layer entra ma la mappa resta dov'è (AGEA con la 0.3.7: zoom 4.3 su mezza Europa), prima della 0.3.8 `rndtDate=modified` non è un valore valido e l'intervallo di date finisce sulla data predefinita del plugin, la revisione; prima della 0.3.9 un ente tra virgolette dà 0 schede; prima della 0.3.11 `rndtIpa` è ignorato; prima della 0.5.0 un `~wmts~` non va sulla mappa. Nel registro dal 2026-11-01 c'è la 0.5.0.
- **I dati li scarica il browser di chi apre.** Un servizio solo `http://` può non vedersi su una pagina https; un WMS senza CORS non si legge, e probabilmente nemmeno uno che manda due intestazioni `Access-Control-Allow-Origin`: l'ArcGIS ISPRA, che le manda, dava `Failed to fetch (0)` in una pagina MapLibre (prova del 30 agosto 2026), ma in GeoLibre web la causa non è isolata, perché lì il servizio era dichiarato anche `http://`; un servizio lento resta lento. Lo stesso link può funzionare per un servizio e non per un altro della stessa scheda.
- **La ricerca è dal vivo.** Il link riapre la ricerca, non i risultati di oggi: se il catalogo cambia, cambiano anche le schede. Per una consegna che resta uguale serve un progetto (vedi [`geolibre.md`](./geolibre.md)).
- **Solo la prima pagina**, e senza i filtri che il plugin non ha: dillo all'utente quando la CLI li elenca su stderr.
- **`rndtView` e le schede nazionali.** Se nella pagina c'è una scheda con riquadro nazionale, la mappa si apre sull'Italia intera.
- **Lunghezza.** Un link con molti layer supera i 2.000 caratteri, la soglia oltre cui alcune app di posta e chat lo tagliano (circa 15 layer).
