# Changelog

Tutte le modifiche rilevanti di questo progetto sono documentate qui.

Il formato segue [Keep a Changelog](https://keepachangelog.com/it/1.0.0/); il progetto segue [Semantic Versioning](https://semver.org/lang/it/).

## [3.19.0] - 2026-12-30

La tabella dei risultati ora si legge e si usa. Ogni scheda sta su una riga e il suo identificativo è sempre intero, quindi si può copiare per aprirla: prima finiva spezzato su più righe, e quindici schede ne occupavano più di cento.

### Changed

- **`search --format table`** (issue #61): una riga per scheda, `id` mai spezzato. `title`, `org` e `license` si accorciano con `…`, `updated` è senza ora, `author` e `bbox` non ci sono più. Se il terminale è stretto escono `license`, `org` e `updated`, e la tabella dice quali. `csv`, `compact`, JSON e i profili `gis` e `qgis` non cambiano.

## [3.18.0] - 2026-12-30

Ora puoi cercare solo i dati aperti, aggiungendo `--open` a qualsiasi ricerca. La regola è quella che AgID ha scritto nella pagina ufficiale a novembre: una scheda è open data se l'ente lo ha dichiarato nel campo apposito. Oggi sono 16.885 schede su 24.089. Il filtro passa anche nel link che apre la ricerca sulla mappa.

### Added

- **`--open`** su `search` e `footprints`: solo le schede con `isOpendata` non vuoto (`_exists_:isOpendata`), la stessa regola del campo `open` negli output. Nel link GeoLibre diventa `rndtOpen=1`. Chi dichiara la licenza solo nei vincoli d'uso resta fuori.
- **Libreria**: `search(open_data=)` e `geolibre_search_url(open_data=)`.

### Fixed

- **`discover --what sort_values`**: aggiunti `title:asc` e `title:desc`; `relevance` è l'ordine predefinito, non un valore ignorato; `dateDescending` e `dateAscending` non sono più nella pagina ufficiale.

## [3.17.1] - 2026-12-30

Cercando il codice di un ente ora trovi solo codici che funzionano. Prima, per l'Istituto Nazionale di Geofisica e Vulcanologia e per alcune schede di ARPAV, l'elenco proponeva codici che poi non davano nessun risultato, e il codice giusto dell'INGV non compariva.

### Fixed

- **`discover --what ipa`** (issue #58): i codici vengono dal campo su cui filtra `--ipa` (`apiso_Identifier_s`), non dall'id del catalogo. L'INGV è `ingv`, con 3 schede, al posto di tre codici inesistenti; tolti gli 11 codici ricavati da schede ARPAV senza prefisso, che si trovano con `--org ARPAV`. Il vocabolario passa da 190 a 177 codici, e ognuno dà con `--ipa` il numero di schede indicato.

## [3.17.0] - 2026-12-30

Ora puoi vedere sulla mappa anche i dati pubblicati con ArcGIS, il programma usato da molte regioni e agenzie ambientali. Prima, se una scheda aveva solo un servizio di questo tipo, l'elenco dei layer restava vuoto e il link alla mappa mancava, come per gli alberi monumentali della Lombardia. Ora l'elenco c'è, ogni layer che si può mostrare ha il suo link, e per gli altri viene detto il motivo.

### Added

- **`resources --layers` legge i servizi ArcGIS REST** (issue #33): MapServer, ImageServer e FeatureServer, `kind` `arcgis`, `name` l'id del layer. Il link c'è se il servizio dà immagini, ha il CORS e un'immagine di prova in EPSG:3857 arriva; un FeatureServer dà elementi e non immagini, quindi niente link. `--probe` vale anche per questi layer.
- **`get`**: `geolibre_map_url` usa i servizi ArcGIS REST quando la scheda non ha un WMS o un WMTS da mettere sulla mappa. I link già dati non cambiano.
- **Libreria**: `parse_arcgis_url`, `parse_arcgis_service`, `arcgis_check_url`.

## [3.16.0] - 2026-12-30

Ora puoi sapere se i layer di un servizio di mappe si vedono davvero. Un servizio può rispondere ed elencare i suoi layer, e poi non disegnarne nessuno: chiedendo l'elenco dei layer di una scheda, per ciascuno arriva anche l'esito di una piccola mappa di prova, con il messaggio d'errore del server quando non la disegna. Di default si prova solo il layer della scheda; su richiesta tutti i layer del servizio, utile per dire a un ente quali non funzionano. Se i layer da provare sono più di 20 la prova non parte da sola: ti viene detto quanti sono e scegli tu.

### Added

- **`resources --layers --probe record|all|none`** (issue #31): GetMap di prova sui layer WMS, esito in `getmap` (`ok`, `server-error`, `no-response`, `null` se non provato) e `getmap_error`. `record` (default) prova i layer della scheda, tutti per una scheda di servizio; `all` tutti; `none` nessuno. Senza `--probe`, un servizio con più di 20 layer da provare non viene provato: un avviso su stderr dice quanti sono e `--probe record` li prova tutti. La scala della prova sta dentro `Min/MaxScaleDenominator` del layer: fuori scala un layer rotto darebbe un'immagine vuota.
- **Libreria**: `list_layers(probe=, record_type=, probe_limit=)`, `wms_getmap_check_url`, `probe_wms_layer`; `parse_wms_capabilities` dà `min_scale` e `max_scale` per layer.

### Changed

- **Vocabolario dei codici IPA** rigenerato: cinque enti nuovi con schede nel catalogo (Provincia di Rimini, Comuni di Pontassieve, Pelago e Rufina, INGV), anagrafica IPA aggiornata.

### Fixed

- **Link GeoLibre con un tema INSPIRE**: tolta la nota secondo cui il plugin cerca il tema solo con il nome italiano. Dalla versione 0.5.3 il plugin ne cerca tutte le forme, come la CLI.

## [3.15.0] - 2026-11-08

Ora puoi cercare i dati del Repertorio per argomento, scegliendo uno dei 34 temi europei INSPIRE o uno dei 9 grandi gruppi che li raccolgono, come «Mare e Atmosfera» o «Scienze della Terra». Prima una ricerca sull'idrografia trovava solo le schede scritte con il nome italiano del tema: ora trova anche quelle che lo riportano in inglese o con una sigla, e passa da 857 a 1.022 schede. Il filtro si combina con gli altri, per esempio un tema e un ente, e un elenco consultabile anche senza connessione mostra tutti i gruppi e i temi disponibili.

### Added

- **`--inspire-theme` e `--inspire-cluster`** su `search` e `footprints`: uno o più temi (codice o nome italiano o inglese, es. `hy,ps`) o cluster (es. `mare-atmosfera`), in AND con gli altri filtri. La clausola su `INSPIRETheme_s` contiene tutte le forme del tema presenti nel catalogo: nome italiano, inglese, codice e grafie osservate. Solo dataset e serie: i servizi non hanno il tema.
- **`discover --what inspire_themes`**: albero offline dei 9 cluster e dei 34 temi.
- **Libreria**: `search(inspire_theme=, inspire_cluster=)` e `inspire_tree()`.
- **Link GeoLibre**: un solo tema diventa `rndtTheme`, con una nota perché il plugin cerca solo il nome italiano; più temi o un cluster finiscono in `untranslated`.

## [3.14.0] - 2026-11-02

### Changed

- **`geolibre_map_url` e `resources --layers` anche per i WMS che non dichiarano EPSG:3857**: se un layer del servizio non lo dichiara, una GetMap di prova in EPSG:3857 (64x64 px, `Origin: https://web.geolibre.app`) dice se il server lo disegna lo stesso, come `prepareWms` del plugin openrndt-geolibre. Se sì, i layer hanno `crs` EPSG:3857 e possono avere il link: ortofoto 2015 della Lombardia (solo 32632), PAI della Sicilia (solo 25833), Edifici 3D di ARPA Piemonte. In libreria: `wms_probe_url()` e `wms_draws_3857()`.

### Fixed

- **CORS dei WMS**: `geolibre_url` e `geolibre_map_url` davano il link anche a WMS il cui GetCapabilities non risponde con CORS, che GeoLibre web non sa leggere. Ora `cors` vale anche per i WMS (dal GetCapabilities, nessuna chiamata in più) e senza CORS il link è `null`, con una nota.

## [3.13.0] - 2026-11-02

### Changed

- **`license` anche dai vincoli d'uso**: quando `isOpendata` non nomina una licenza, `license` prende i valori di `apiso_OtherConstraints_s` e `apiso_AccessConstraints_s` che ne nominano una (URL Creative Commons, URI delle licenze EU, sigle CC BY/CC0, IODL, ODbL), riportati come sono. Le frasi sull'accesso («Nessuna limitazione al pubblico accesso», «Dato pubblico») restano fuori. `open` non cambia e resta legato a `isOpendata` (#28). Le ortofoto AGEA e il DUSAF lombardo passano da `license: null` a CC BY 4.0; delle 6.944 schede con `apiso_OtherConstraints_s` e senza `isOpendata`, 3.105 ottengono una licenza (2026-11-02). Vale per `compact`, per il JSON di `get` e per `record_license()` in libreria.

## [3.12.0] - 2026-11-01

### Added

- **`geolibre_map_url` in `get`**: subito dopo `geolibre_url`, l'indirizzo che apre GeoLibre web con il layer della scheda già sulla mappa, quando ce n'è uno che GeoLibre web sa disegnare (WMTS in griglia Web Mercator con CORS sulle tile, WMS https in EPSG:3857); altrimenti `null`. Il layer si sceglie come nel plugin: quello nominato da un link della scheda (`LAYERS=`), l'unico, o quello col titolo più vicino. `get` legge le capabilities dei servizi; `--no-map-link` salta queste chiamate. Ortofoto AGEA 2022: `…&rndtLayer=agea%3AOI%3ADATEVOLO%3Am001%2B-%2B%2B-%2B2026-09-25%2B12%3A42%3A55~wmts~AgEA_Ortofoto_AgEA_2022`. In libreria: `geolibre_map_url()` e `pick_map_layer()`.
- **WMTS in `resources --layers`**: un `geolibre_url` per ogni layer WMTS disegnabile in GeoLibre web, con le regole del plugin openrndt-geolibre 0.5.0: griglia Web Mercator (EPSG:3857, 900913, 102100) a 256 px con id delle matrici «prefisso + zoom», template RESTful o GetTile KVP, indirizzi `http://` riportati a https sullo stesso host, e una tile di prova per servizio con `Origin: https://web.geolibre.app` per il CORS. Le righe hanno `kind`, `tile_url` e `cors` in più (anche nel CSV). Verificato dal vivo: AGEA 2022 e Lombardia Ortofoto 2021 sì; Lombardia 2024 (solo EPSG:7791), CSI Piemonte (solo 32632) e Bolzano (id `00`, `01`) no, con la nota che dice perché. In libreria: `parse_wmts_capabilities()`, `plan_wmts_layer()`, `web_mercator_zooms()`, `upgrade_to_https()`.

### Fixed

- **`get` e `search --id` con un fileid diverso dall'id del catalogo**: le ortofoto AGEA hanno `_id` `agea:OI:DATEVOLO:m001+-++-+2026-09-25+12:42:55` e fileid `agea:OI:ORTOIMMAGINI:m004`. Con il fileid `get` diceva «Metadato non trovato» e `search --id` usciva con il 404 grezzo; ora si risale all'`_id` con `fileid:"…"`, e un id che non esiste in nessuna delle due forme dà «Metadato non trovato». `geolibre_url` di `get` usa l'`_id`, che è quello che il plugin apre.
- **WMTS riconosciuto dall'URL**: un indirizzo con `/wmts` nel path o `SERVICE=WMTS` è WMTS anche se la scheda dichiara un altro tipo (AGEA: «ImageServer»), in `resources` e nei `resources` di `compact`; un `…/WMTSCapabilities.xml` non è più un download.

### Changed

- Skill `rndt-explorer` 3.13.0: `geolibre_map_url` e i WMTS in `references/browser-links.md`.
- `get --xml` e `--html` accettano anche il fileid (ortofoto AGEA); un errore del server su una scheda esistente resta l'errore HTTP originale.
- Vocabolario IPA rigenerato (2026-11-01): 182 codici (169 nell'Indice PA), 23.747 schede; anagrafica 23.771 enti.

## [3.11.0] - 2026-10-10

### Added

- **Enti senza schede nel RNDT** ([#44](https://github.com/ondata/openrndt/issues/44)): se `discover --what ipa --match` non trova nulla nel vocabolario, cerca nell'anagrafica completa dell'Indice PA (23.757 enti, ora nel pacchetto) e restituisce gli enti con `schede: 0`, con un avviso su stderr. `--match "comune di palermo"` dava un elenco vuoto, ora dà `c_g273`: il nome è giusto, l'ente non pubblica sul RNDT. Prima le categorie che pubblicano più schede (un Comune prima di una scuola). Lo stesso ripiego nei suggerimenti di `--org` su zero risultati. In libreria: `find_ipa_registry()`.
- **Categoria IPA dell'ente** nel vocabolario e nell'anagrafica: `categoria` e `nome_categoria` (`L6`, «Comuni e loro Consorzi e Associazioni»), dal dataset `categorie-enti` dell'Indice PA; colonna `categoria` nella tabella di `discover --what ipa`. Il file `ipa-enti.csv` della release `data-ipa` ha due colonne in più.
- Skill `rndt-explorer` 3.12.0: `discover --what ipa --match` per capire se un ente pubblica in proprio.

## [3.10.0] - 2026-10-10

### Changed

- **Link di ricerca GeoLibre con `--ipa` e con gli enti che hanno una virgola nel nome** ([#40](https://github.com/ondata/openrndt/issues/40), [#42](https://github.com/ondata/openrndt/issues/42)): `--ipa` diventa `rndtIpa` e non è più fra i filtri non tradotti; un ente con una virgola va in `rndtOrg` tra virgolette doppie, così il plugin non lo legge come elenco (Arpae per esteso, 383 schede), e la nota relativa sparisce. Richiede il plugin openrndt-geolibre 0.3.11, nel registro di GeoLibre la 0.3.12 dal 2026-10-10.
- Skill `rndt-explorer` 3.11.0: in `references/browser-links.md` `--ipa` passa nel link come `rndtIpa`; tolto il limite sui nomi di ente con una virgola.
- Skill `rndt-explorer` 3.10.1: per filtrare un ente si parte dal codice IPA (`discover --what ipa --match`, poi `--ipa`), poi `--org`. In `references/search-syntax.md` la sezione «Filtrare per ente» consigliava `apiso_Identifier_s:r_sicili*` ed `EnteResponsabile_s:"…"` esatto come forme robuste: distinguono maiuscole e minuscole (`pcm` 0 schede su 731) e ora sono indicate come da evitare.

## [3.9.0] - 2026-10-10

### Added

- **`--ipa`: ricerca per codice IPA dell'ente titolare** ([#38](https://github.com/ondata/openrndt/issues/38)) in `search` e `footprints`, e `ipa=` in `search()`. Nel RNDT il prefisso dell'id di ogni scheda è il codice IPA del titolare: il filtro non dipende da come è scritto il nome dell'ente (ARPA Veneto ha 245 schede con tre nomi diversi, `--ipa arpa_ve` le trova tutte) e trova anche le schede senza ente responsabile (192 nel catalogo). Il prefisso nel catalogo non ha maiuscole uniformi (`PCM` 731 schede e `pcm` 0, la Sardegna divisa fra `R_SARDEG` e `r_sardeg`): `--ipa` le cerca senza distinguerle (`--ipa r_sardeg` → 766). Più codici separati da virgola, in OR. Nel link GeoLibre `--ipa` non passa.
- **Vocabolario offline dei codici IPA presenti nel RNDT**: `discover --what ipa`, con `--match <testo>` per cercare per codice, nome, acronimo o ente (`--match arpae` → `arpa`); 179 codici, 166 nell'Indice PA. Su zero risultati di `--org` l'avviso propone i codici che contengono il testo. In libreria: `ipa_vocabulary()`, `ipa_vocabulary_date()`, `find_ipa()`, `ipa_clause()`.
- **Anagrafica IPA verificata, aggiornata ogni mese**: il workflow `ipa-registry.yml` scarica gli open data dell'Indice PA, li riduce a codice, nome e acronimo (23.757 enti), li verifica e li pubblica nella release fissa [`data-ipa`](https://github.com/ondata/openrndt/releases/tag/data-ipa), con lo sha256. Il vocabolario lo rigenera `scripts/build_ipa_vocabulary.py` prima di ogni release, con i nomi presi da lì.
- Skill `rndt-explorer` 3.10.0: `--ipa` fra le opzioni e nella sequenza per gli enti che non pubblicano in proprio.

## [3.8.0] - 2026-10-10

### Added

- **Link GeoLibre per l'intera ricerca** ([#27](https://github.com/ondata/openrndt/issues/27)): `search --geolibre-link` stampa solo l'indirizzo che apre in GeoLibre web, nel plugin [openrndt-geolibre](https://github.com/ondata/openrndt-geolibre), la stessa ricerca con i footprint sulla mappa. Con `--format json` lo stesso link è nell'oggetto `geolibre_search` subito dopo `total`, con i filtri che il plugin non ha (`untranslated`) e le differenze su quelli tradotti (`notes`); su stderr «Non applicati nel link» e «Nota sul link». Senza `--bbox` la mappa si apre sul riquadro dei risultati della pagina (`rndtView`). Testo, modalità, riquadro, ente, `--data-category`, date della scheda o di pubblicazione e i principali ordinamenti passano nel link; `--time`, `--modified` e gli altri ordinamenti no. Stesso numero di schede nella CLI e nel pannello su cinque ricerche, con il plugin 0.3.8. In libreria: `geolibre_search_url()` e `results_bbox()`.
- Skill `rndt-explorer` 3.9.0: `references/browser-links.md`, i tre link a GeoLibre web (scheda, layer, ricerca) con versioni e limiti.

## [3.7.0] - 2026-10-10

**Cambia il risultato di `search --org` e `footprints --org`, e il campo `org` degli output.** Chi usava una sigla (`--org arpae`) ora ottiene 0 risultati e, su stderr, il nome per esteso da rilanciare.

### Changed

- **`--org` cerca sull'ente responsabile** ([#23](https://github.com/ondata/openrndt/issues/23)): «contiene» senza distinzione di maiuscole su `EnteResponsabile_s`, lo stesso filtro del plugin [openrndt-geolibre](https://github.com/ondata/openrndt-geolibre). Prima cercava la frase su `apiso_OrganizationName_txt`, che contiene anche il contatto del metadato, e perdeva record: Regione Piemonte passa da 363 a 613 schede, Regione del Veneto da 527 a 758; `--org "csi piemonte"` non trova più le schede della Regione Piemonte, di cui CSI è solo il contatto. Le sigle, che stanno solo nel campo del contatto, danno 0: `--org arpae` era 394. Tre schede senza `EnteResponsabile_s` non si trovano più. `--org-exact` invariato.
- **`org` negli output è l'ente responsabile** (`EnteResponsabile_s`, e solo se manca `apiso_OrganizationName_txt`), in `compact`, `table`, `csv`, `footprints`, `get` e in libreria (`compact_results`, `item_record`): per molte schede della Regione Piemonte era «CSI Piemonte».
- **Su zero risultati `--org` propone i nomi per esteso**: la ricerca esplorativa cerca il token più lungo come frase sul campo del contatto, dove ci sono anche le sigle, e restituisce gli enti responsabili trovati lì. Per `--org arpae` propone «Agenzia Regionale per la Prevenzione, l'Ambiente e l'Energia dell'Emilia Romagna». Se il nome non è in nessun ente responsabile ma compare fra gli enti citati nel metadato, l'avviso dice in quante schede e dà il comando per trovarle: `--org csi` → «compare in 272 schede fra gli enti citati nel metadato (chi lo compila o distribuisce, o una sigla): openrndt search --q 'apiso_OrganizationName_txt:"csi"'». CSI Piemonte compila i metadati per la Regione Piemonte e non è mai ente responsabile.

### Added

- **`record_org(source)`** in libreria: l'ente del record, la stessa regola del campo `org`.

## [3.6.0] - 2026-10-09

### Added

- **`resources --layers`** ([#30](https://github.com/ondata/openrndt/issues/30)): legge le GetCapabilities di ogni WMS della scheda e restituisce `layers`, un elemento per layer con nome, ognuno con un `geolibre_url` che apre GeoLibre web con quel layer già sulla mappa (`rndtLayer=<id>~wms~<nome>`, plugin [openrndt-geolibre](https://github.com/ondata/openrndt-geolibre) 0.3.5 o successivo). Se il layer non si può aggiungere, `geolibre_url` è `null` e `note` dice perché (nessun CRS disegnabile, nome già in un altro servizio della scheda); una `note` avvisa dei servizi solo `http://`. Sostituisce `--check`. In `table`/`csv` le righe sono i layer. In libreria: `geolibre_url(id, layers=…)` e, esportate, `list_layers`, `parse_wms_capabilities`, `wms_layer_crs`, `capabilities_url`, `service_base_url`, `extract_resources`, `check_resources`.

### Fixed

- **Un trattino isolato in `--q` non azzera più la ricerca** ([#32](https://github.com/ondata/openrndt/issues/32)): in `all` e `any` le parole senza lettere né cifre sono scartate. Il ` - ` di un titolo incollato diventava `\-` in AND e dava 0 risultati: «DTM LiDAR con risoluzione a terra 1 metro - Regione Sicilia» passa da 0 a 1 scheda. `lucene` e le `q` con sintassi Lucene restano invariate; una `q` di soli segni è un errore.

## [3.5.0] - 2026-10-04

### Added

- **`geolibre_url` accanto a `url`** ([#24](https://github.com/ondata/openrndt/issues/24)): l'indirizzo che apre il record in GeoLibre web dentro il plugin [openrndt-geolibre](https://github.com/ondata/openrndt-geolibre), `https://web.geolibre.app/?plugin=openrndt-geolibre&rndt=<id>` con l'id codificato. A chi non ha il plugin GeoLibre lo propone con «Trust and load». È in `search` (`compact`, `csv`, profili `gis` e `qgis`, e nel JSON accanto a ogni risultato), in `get` e nelle proprietà di `footprints`; in `--format table` esce, come `url`. In libreria: `geolibre_url(item_id)`, e la chiave `geolibre_url` su ogni risultato di `search()`. Funziona su web.geolibre.app, non ancora in GeoLibre Desktop 3.2.0 né con `layout=viewer` (opengeos/GeoLibre#2898).

## [3.4.0] - 2026-10-04

**Cambia il risultato di `search` e `footprints` per le query di più parole.** Chi ha script con `--q "a b"` e si aspettava l'OR può aggiungere `--q-mode any`.

### Changed

- **Le parole di `--q` sono unite in AND** (`--q-mode all`, default). L'API di RNDT usa l'OR fra termini separati da spazio, e una query comune di più parole trovava l'intero catalogo: `copertura del suolo` dava 23.820 record, ora 1.415. Le parole sono escapate (caratteri speciali Lucene), le wildcard `*`/`?` restano attive.

### Added

- **`--q-mode all|any|lucene`** su `search` e `footprints`, e `q_mode` nella funzione di libreria `search()`. `any` rimette l'OR, `lucene` passa la `q` intatta.
- Una `q` con sintassi Lucene passa intatta in ogni modalità: `campo:valore`, virgolette, parentesi, `AND`/`OR`/`NOT` in maiuscolo, `-termine`, `+termine`, fuzzy (`termine~1`) e boost (`termine^2`). Un valore di `q_mode` non valido solleva `ValueError` (CLI: uscita 2) anche senza `q`. Le query scritte per le versioni precedenti in sintassi Lucene restituiscono gli stessi risultati; in queste query lo spazio resta un OR.

## [3.3.1] - 2026-09-22

### Fixed

- **`get`, `get --xml`/`--html` e `resources` accettano un UUID nudo** (es. `openrndt get 7832b30d-8e4a-4900-836d-1d4e960c3325`, senza il prefisso d'ente). L'endpoint item risolve solo la forma `prefisso:uuid`: prima la CLI rispondeva «Metadato non trovato» per un ID che invece esiste. Ora l'UUID viene risolto con una ricerca e si tiene l'unico risultato che lo contiene nell'ID (la ricerca testuale su un UUID porta anche falsi positivi): zero risultati → `ItemNotFoundError`, più di uno → nuova `AmbiguousItemIdError` con i candidati. `search --id` con UUID nudo viene risolto allo stesso modo prima della chiamata filtrata. `resolve_item_id` è esportato anche come API di libreria. Gli ID già in forma `prefisso:uuid` restano invariati (nessuna chiamata aggiuntiva).

## [3.3.0] - 2026-08-31

**La modifica a `get` è additiva**: nessuna chiave preesistente cambia nome o
valore. Le sette della busta (`_index`, `_id`, `_version`, `_seq_no`,
`_primary_term`, `found`, `_source`) restano identiche e i campi nuovi si
aggiungono in cima, quindi i `jq` scritti per le versioni precedenti continuano
a funzionare senza modifiche.

### Added

- **`get` con `--format json` (default) restituisce un documento normalizzato** invece della busta Elasticsearch grezza: stessi campi delle risposte di `search` (id, title, org, type, category, date updated/indexed) più `data_date` (data del dato), `contact` (nome/email/sito del punto di contatto designato, da `PuntoDiContatto*`), `bbox` (da `envelope_geo`), `lineage`, `resources` (come `resources --no-check`) e `url` (permalink citabile). `_source` e i flag della busta restano inalterati in coda.
- **`get --raw`**: ripristina la busta Elasticsearch completa, comportamento ante 3.3.0.
- **`search --format compact` arricchito di due campi**: `email` (punto di contatto designato, `PuntoDiContattoEmail_s`) e `download` (URL dichiarati da `url_download_s` + `url_http_download_s`, normalizzati in lista).
- **`--raw` con `--xml`/`--html` è un errore esplicito** invece di essere ignorato in silenzio, come già `--xml` insieme a `--html`.
- **Helper del documento normalizzato esposti come API di libreria**: `item_record`, `contact_point`, `download_urls`, `bbox_from_envelope`.
- **`resources` legge anche `resources_nst`**: le risorse con tipo assegnato dal catalogo (`url_s` + `url_type_s`) ora hanno precedenza su `link`/`links_s`/`webServices_s`, deduplicando per URL.

### Changed

- Il set di regole di ruff è dichiarato esplicitamente in `pyproject.toml` (`E`, `W`, `F`, `I`): il default (`E4`, `E7`, `E9`, `F`) non vedeva spazi in coda e import fuori ordine.
- Il contratto documentato di `get` (reference della skill, `references/result-structure.md`) coincide ora con l'output reale, che prima non lo rispettava.

## [3.2.0] - 2026-08-30

### Fixed

- **`resources` non dichiara più morti i server con TLS legacy**: la probe usa un contesto TLS con `DEFAULT:@SECLEVEL=1`. Diversi GeoServer di enti pubblici (es. `sgi2.isprambiente.it`) negoziano solo TLS 1.2 con `AES128-SHA`, che OpenSSL a livello 2 rifiuta: httpx otteneva `Connection reset by peer` mentre curl rispondeva 200. Certificato e hostname restano verificati. Inoltre, se la `HEAD` fallisce per un errore di trasporto (non per timeout, che non viene ritentato), si riprova con una `GET` in streaming prima di segnare l'errore; `method` riporta l'ultimo tentativo.
- **`discover --what search_params` diceva il contrario del vero su due punti.** L'operatore implicito fra termini di `--q` è **OR**, non AND (`catasto siciliana` → 8.903 = `catasto OR siciliana`; `catasto AND siciliana` → 1): per restringere serve `AND` esplicito. E il leading wildcard funziona anche su campo esplicito (`EnteResponsabile_s:*Siciliana` → 62), mentre la codelist lo dava per non supportato. `discover --what sort_values` marcava `relevance` come «verificato»: è ignorato dal server come `dateDescending`.

### Note

- Il check di `resources` resta una prova di raggiungibilità del GetCapabilities: un WMS può rispondere 200 lì e fallire su ogni GetMap (visto sul PCN, `wms.pcn.minambiente.it`, che non raggiunge il proprio PostGIS). Per dichiarare un servizio usabile serve una GetMap reale (vedi la skill, `references/ogc-services.md`).

## [3.1.0] - 2026-08-29

### Added

- **`open`, `license` e `url` negli output sintetici**: `compact`, i tre profili di `table`/`csv` e le proprietà del GeoJSON di `footprints`. `open` è vero quando il record dichiara `isOpendata`, `license` sono i valori di quel campo diversi dai marcatori `opendata`/`open data`, riportati **come sono**: il RNDT non li normalizza e nello stesso campo convivono `CC BY 4.0`, `CCBY`, URL e paragrafi di disclaimer. Misurato su 3000 record: il campo è presente sul 72%, che scende al 55% escludendo l'Agenzia delle Entrate (1177 record da sola), e in un terzo dei casi contiene il solo marcatore, quindi `open: false` significa «l'ente non l'ha dichiarato lì», non «dato chiuso». `url` è il permalink `rel="alternate"` di tipo `text/html` della scheda sul portale, per citare la fonte senza ricostruire l'URL.
- `openrndt.record_license()` e `openrndt.record_url()` esposti come API di libreria.
- In `--format table` le tre colonne sono adattate alla lettura: `url` non viene stampata, `open` esce come sì/no e `license` è troncata a 60 caratteri. In `csv`, `compact` e `footprints` i valori restano interi.

### Fixed

- **`--bbox` è validata prima della chiamata di rete**: quattro valori numerici, longitudini fra -180 e 180, latitudini fra -90 e 90, `xmin < xmax`, `ymin < ymax`; in caso contrario uscita con codice 2 e messaggio esplicito. Il RNDT ignora in silenzio una bbox malformata e risponde con il catalogo intero: `--bbox "non,valido"` e `--bbox "12,45,11"` restituivano 23.738 record con codice 0, un falso successo per chi aveva chiesto una provincia.
- `codelists.py` documentava `AmbitoTerritoriale_s` con i valori `Provinciale` e `Comunale`, che in catalogo non esistono: i valori reali sono `Regionale`, `Nazionale` e `Locale` (più `Regional`/`Local` in inglese), e il campo manca sul 28% dei record. `discover --what lucene_fields` riportava quindi una codelist falsa.

### Note

L'header CSV cambia per l'aggiunta delle tre colonne: la modifica è additiva, chi legge per nome di colonna non è toccato, chi legge per posizione sì.

## [3.0.0] - 2026-08-09

### Changed

- **Rottura del formato di output**: negli output `table`, `csv`, `compact` e nelle proprietà del GeoJSON di `footprints`, il campo `updated` è ora `_source.apiso_Modified_dt` — la data della **scheda di metadato**, la stessa su cui filtrano `--updated-from`/`--updated-to`. L'istante di indicizzazione nel catalogo (`_source.sys_modified_dt`, che l'API espone come campo top-level `updated`) si chiama ora `indexed`. Prima le due grandezze condividevano il nome `updated`: si filtrava su un campo e se ne leggeva un altro, e un ordinamento per `apiso_Modified_dt:desc` mostrava una colonna scorrelata dall'ordine. Chi consuma `compact`/`csv`/GeoJSON deve rileggere il campo corretto; con `--format json` (payload grezzo dell'API) nulla cambia.
- La tabella del profilo `default` di `search` mostra anche la colonna `org` (`apiso_OrganizationName_txt`): `author` resta, ma contiene la sorgente di harvest (es. `csw.piemonte`), non l'ente responsabile.

### Added

- **`search --org` e `search --org-exact`** (anche su `footprints`): ricerca per ente responsabile. `--org` cerca la frase su `apiso_OrganizationName_txt`, campo analizzato e quindi case-insensitive e insensibile all'ordine dei token (`--org "comune di torino"` → 269 record, solo Comune di Torino); `--org-exact` fa il confronto esatto e case-sensitive su `EnteResponsabile_s`. Prima serviva scrivere la clausola Lucene a mano, e le forme più intuitive fallivano in silenzio.
- Su zero risultati con `--org`, la CLI esegue **una query esplorativa** e stampa i nomi di ente realmente presenti in catalogo che somigliano a quello cercato (l'API RNDT ignora il parametro `facet`, quindi l'aggregazione è a valle): `--org "comune di bologna"` → `Citta' metropolitana di Bologna | Regione Emilia-Romagna`, cioè chi pubblica davvero quei dati.
- La tabella di `search` porta in calce la legenda delle colonne data, e con `--format json` la CLI ricorda su stderr — solo quando la ricerca usa un filtro o un ordinamento sulle date — che nel payload grezzo `updated` è l'indicizzazione.
- `openrndt.record_dates()` e `openrndt.organization_names()` esposti come API di libreria, insieme a `compact_results()`.
- `search` e `footprints` con 0 risultati stampano su stderr **suggerimenti contestuali** (allargare `--q` con wildcard, rimuovere `--data-category`/`--time`/`--bbox`, ricerca per ente con `--org`, ricerca per territorio) invece del solo «Nessun risultato».
- Se l'API risponde con errore HTTP mentre è attivo `--sort`, il messaggio su stderr ricorda i campi ordinabili su RNDT (`title`, `apiso_Modified_dt`, forma `campo:asc|desc`) e rimanda a `discover --what sort_values`.
- `resources` accetta **più ID in batch** (`resources <id1> <id2> …`): health-check di un gruppo di metadati in un comando; gli errori per-record (`ItemNotFoundError`, HTTP, rete) producono una voce con `error` senza fermare gli altri. Con un solo ID il formato dell'output resta invariato.
- `resources --check` **segue i redirect** (max 3) ma solo verso **host pubblici**, con la stessa validazione dell'URL iniziale: l'endpoint ARPA Veneto catalogato in `http` (301→`https`) ora risulta `ok=true, redirected=true` invece del falso negativo `ok=false`; un redirect verso un host non pubblico non viene seguito ed espone `error=redirect-blocked:…`.
- `resources --check` riporta per ogni endpoint **`latency_ms`** (durata complessiva della probe) e i campi `redirected` / `redirect_count` / `redirect_url` (prima destinazione).

### Fixed

- **`latency_ms` di `resources --check` era sempre sbagliato**: la misura veniva presa in secondi ed emessa come millisecondi, quindi ogni probe sotto il mezzo secondo risultava `0` (live: WMS/WFS/download ISPRA tutti a `0`, ora 147/139/129 ms). Il test esistente passava anche col difetto: ora la durata è iniettata e il valore atteso è esatto.
- Il suggerimento su zero risultati indicava per gli enti il campo peggiore, `contact_organizations_s` con wildcard, descrivendolo come «esatto e case-sensitive»: quella forma restituisce 0 con la minuscola (`*bologna*`) e, con la maiuscola, centinaia di record di altri enti che semplicemente *nominano* quel territorio. Ora rimanda a `--org`.

## [2.0.0] - 2026-08-09

### Changed

- `search --profile` senza `--format` esplicito ora produce direttamente una tabella, invece di stampare JSON ignorando in silenzio il preset di colonne. **Cambio di comportamento**: chi usava `search --profile gis` in uno script aspettandosi JSON deve aggiungere `--format json`.
- `search --profile` combinato con `--format json` o `--format compact` espliciti avvisa su stderr che il preset non si applica; l'output e il codice di uscita restano invariati.

## [1.1.0] - 2026-08-09

### Added

- Comando `resources`: estrae gli endpoint WMS/WFS/download di un metadato e ne verifica la raggiungibilità con un probe leggero (`HEAD`, fallback `GET` in streaming, senza mai scaricare il body). Blocca gli URL che non puntano a indirizzi pubblici e non segue i redirect.
- Comando `footprints`: esporta le bounding box dei risultati come GeoJSON FeatureCollection, pronto per QGIS.
- `search --profile gis` e `search --profile qgis`: preset di colonne per analisi rapida e per flussi QGIS/script (`wms_url`, `wfs_url`, `download_url`, `xmin..ymax`).
- Filtri temporali in `search`: `--updated-from`/`--updated-to` (su `apiso_Modified_dt`) e `--published-from`/`--published-to` (su `apiso_PublicationDate_dt`).
- `search --bbox-crs` accetta gli alias `EPSG:4326`, `CRS:84` e `WGS84`.
- Flag globale `--version` / `-V`, prima assente.
- Riferimento sul catalogo via CSW nella skill `rndt-explorer`, per flussi GDAL/OGR e QGIS.

### Fixed

- La versione del pacchetto ora ha una fonte unica (`pyproject.toml`, letta via `importlib.metadata`). Prima viveva in tre punti allineati a mano e uno era rimasto indietro: la CLI si annunciava a RNDT come `openrndt/0.1` pur essendo alla 1.0.0.
- Le date passate ai filtri sono validate anche sul calendario: `2024-13-40` viene rifiutata invece di finire nella query.
- La query utente `-q` viene racchiusa tra parentesi quando è combinata con altri filtri, così un `OR` non cambia significato per la precedenza di `AND`.

### Changed

- Documentazione allineata alle verifiche live sull'API: solo `title` e `apiso_Modified_dt` sono ordinabili; `apiso_PublicationDate_dt` esiste ed è filtrabile ma non ordinabile.

## [1.0.0] - 2026-07-17

### Added

- Type-checking `mypy --strict` in CI e come dipendenza dev.
- `py.typed` (PEP 561): la libreria distribuisce i tipi a chi la importa.
- CI GitHub Actions (`.github/workflows/ci.yml`): ruff, mypy, pytest su push/PR, matrice Python 3.12/3.13.
- Opzione globale `--timeout` per il timeout HTTP per singolo tentativo (default 30s).
- Metadata PyPI: `Repository`/`Issues` in `[project.urls]`.
- Sezione README per l'installazione da PyPI (`uv tool install openrndt` / `uvx`).
- Suite di test estesa a 55 test, coverage 99%.

### Fixed

- `--format <valore-invalido>` produceva un traceback completo invece di un messaggio leggibile: ora catturato ed esce con codice 2, coerente col principio "mai uno stack trace".

## [0.1.0] - 2026-05-27

### Added

- Comandi `search`, `get`, `discover` (MVP read-only sul RNDT).
- Libreria Python parallela alla CLI (`search`, `get_item`, `get_item_xml`, `get_item_html`, `ItemNotFoundError`).
- Formati di output `json` (default), `table`, `csv`, `compact` (NDJSON per agenti AI).
- Gestione errori pensata per orchestrazione LLM: mai stack trace, exit code distinti (0/1/2), messaggi self-contained su stderr.
- Retry esponenziale su timeout/5xx (`tenacity`).
- Codelist offline (ISO 19115, campi Lucene, formati) per `discover`, senza chiamate di rete.
- Skill Claude Code `rndt-explorer` per l'esplorazione guidata del catalogo.
- Bug noti dell'API RNDT documentati e compensati (`dataCategory` che non filtra, `sort` "amichevole" ignorato, item inesistente → 200 con `found: false`).
