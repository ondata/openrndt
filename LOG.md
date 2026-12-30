# LOG

## 2026-12-30 (release 3.19.0)

- Tabella di `search` con una riga per scheda e id intero (#61, PR #62). Vocabolario IPA non rigenerato: è quello della 3.17.1, stesso giorno.

## 2026-12-30 (#61: tabella leggibile)

- `search --format table`: una riga per scheda, id mai spezzato. 15 schede a 130 colonne passano da 136 a 21 righe. Via `author` e `bbox`, date senza ora; in un terminale stretto escono `license`, `org`, `updated`, con avviso. `csv`, `compact`, JSON e profili invariati.

## 2026-12-30 (data della pagina API)

- `scripts/verifica_segnalazioni.py` avvisa se la pagina ufficiale delle API non è più quella del 6 novembre 2026: quella modifica era stata vista solo il 30 dicembre.

## 2026-12-30 (release 3.18.0)

- `--open` per i soli dati aperti e valori di `--sort` aggiornati (PR #60). Vocabolario IPA non rigenerato: è quello della 3.17.1, stesso giorno.

## 2026-12-30 (`--open`)

- `--open` su `search` e `footprints`: `_exists_:isOpendata`, regola scritta da AgID nella pagina API del 6 novembre e già usata dal plugin (`rndtOpen`). `discover --what sort_values` allineato alla stessa pagina.

## 2026-12-30 (riverifica delle segnalazioni ad AgID)

- Nuovo `scripts/verifica_segnalazioni.py`: 25 voci con `True` (aperta) o `False` (risolta) e la loro prova. Una prova fallita è NON CONCLUSA, mai RISOLTA; `--tutte` controlla anche che le risolte non tornino.
- Risolte dalla pagina API del 6 novembre: operatore OR spiegato, nomi dei campi, `modified`, limite di `num`. 16 voci ancora aperte.

## 2026-12-30 (#48 segnalata ad AgID)

- Inviato il punto 8: 54 schede di 6 enti che con il fileid non si aprono. Aggiornati il documento unico delle segnalazioni (fuori da git) e la tabella di `known-issues.md`.

## 2026-12-30 (release 3.17.1)

- Codici IPA che `--ipa` trova davvero (#58, PR #59). Vocabolario rigenerato nella stessa PR.

## 2026-12-30 (#58: codici IPA dal campo di `--ipa`)

- Il vocabolario contava il prefisso dell'`_id`; ora quello di `apiso_Identifier_s`, su cui filtra `--ipa`. Da 190 a 177 codici, verificati tutti: `--ipa` dà lo stesso numero di `schede`. Fuori 11 schede ARPAV senza prefisso.
- `_id` diverso dal fileid (#48): 80 schede su 24.089. In 26 il catalogo ha solo `+` al posto degli spazi e la scheda si apre lo stesso; le altre 54, di 6 enti, con il fileid non si aprono. In 35 l'`_id` è un altro id più data e ora, in 26 di queste l'id di un'altra scheda del catalogo: sembrano schede duplicate.

## 2026-12-30 (release 3.17.0)

- Layer ArcGIS REST in `resources --layers` e `geolibre_map_url` (#33, PR #56). Vocabolario IPA non rigenerato: è quello della 3.16.0, stesso giorno.

## 2026-12-30 (#33: layer ArcGIS REST)

- `resources --layers` e `geolibre_map_url` leggono MapServer, ImageServer e FeatureServer da `?f=json`. ArcGIS conta in `get` solo se WMS e WMTS non danno candidati: i link di prima restano uguali.
- Il link nomina il layer, non il servizio: se due servizi ArcGIS della scheda che disegnano hanno lo stesso id, nessun link (2 schede su 240 hanno due servizi).
- Il CORS va chiesto con `Origin`: senza, 9 servizi su 41 sembravano averlo; con, tutti i 36 MapServer letti.
- `export` accetta `bboxSR` diverso da `imageSR`: il centro della prova viene dal riquadro del servizio nel suo sistema, senza riproiettare.
- Dal vivo, 15 schede solo ArcGIS: 10 con link, 4 FeatureServer, 1 server sparito dal DNS.

## 2026-12-30 (skill: dal dataset al servizio collegato)

- `geolibre_map_url: null` non vuol dire «nessun layer disegnabile»: skill e help corretti, con la procedura per arrivare alla scheda del servizio.
- `apiso_OperatesOn_s` è indicizzato e accetta i caratteri jolly: la ricerca inversa dataset → servizi, che la #10 dava per aperta, funziona. Compilato in 2.531 servizi su 3.065; su un campione di 120, 63 portano a una scheda del RNDT.

## 2026-12-30 (release 3.16.0)

- Mappa di prova per ogni layer WMS (`resources --layers --probe`, #31, PR #54) e nota su `rndtTheme` tolta dal link GeoLibre. Vocabolario IPA rigenerato.

## 2026-12-24 (CSW: SortBy e guida INSPIRE)

- **Corretta un'affermazione sbagliata**: la INSPIRE Technical Guidance Discovery Services v3.1 (testi 2011 e 2023) non cita l'ordinamento, quindi `SortBy` ignorato non è una non conformità INSPIRE. Il difetto resta, riverificato live: contraddice `CoreSortables: Title, Modified` del GetCapabilities. Corretti `ref/csw-rndt.md`, `ref/rest-api-rndt.md`, `known-issues.md` e la issue #5.

## 2026-12-24 (issue sui difetti a monte)

- **#9 risolta a monte**, riprovata nell'interfaccia della Ricerca Dettagliata: 115 risultati con «Considera valori vuoti», 16 senza (a luglio 0 e 15). Aggiornati `known-issues.md` (punto 1 delle segnalazioni) e `advanced-search-form.md`.
- **#4, #5 e #8 chiuse come «not planned»**: difetti ancora presenti, riverificati oggi, già segnalati ad AgID (punti 2, 3 e 6) e non correggibili qui. Lo stato resta nella tabella di `known-issues.md`.

## 2026-12-30 (#31: troppi layer, sceglie l'utente)

- `resources --layers` senza `--probe`: un servizio con più di 20 layer da provare non viene provato, stderr dice quanti sono; `--probe record` esplicito li prova tutti. In libreria `probe_limit`.
- Messina, oggi di nuovo rotta: la prova dentro i limiti di scala dà `server-error`, quella da 4 km del plugin dà un'immagine vuota, cioè `ok` (3 volte su 3).
- Soglia da un campione di schede di servizio: 55 servizi WMS letti su 80, 41 entro 20 layer, 9 oltre 50, uno con 1.129.

## 2026-11-26 (#31: GetMap di prova per layer WMS)

- `resources --layers --probe record|all|none`: una GetMap 64x64 per layer WMS, esito in `getmap`/`getmap_error`. Default `record`: i layer della scheda (tutti per una scheda `service`, perché per titolo vincerebbe il layer sbagliato a Messina).
- La scala della prova sta dentro `Min/MaxScaleDenominator`: l'ortofoto di Messina ha massimo 1:100.000, e la sonda da 4 km (circa 1:223.000) dà un PNG vuoto anche quando il layer è rotto. Stesso punto cieco nel plugin (openrndt-geolibre#45).
- Messina dal vivo: il 2026-10-09 ogni tile z14 dava `msShapefileOpen()`; oggi 72 tile z14 su 72 sono PNG, l'eccezione resta solo su richieste di proporzioni deformate. I test usano le risposte di ottobre.

## 2026-11-10 (README: badge DeepWiki)

- `deepwiki.com/badge.svg` risponde 429 con la pagina «Vercel Security Checkpoint» e su GitHub restava il solo testo: ora badge statico shields.io, stesso link.

## 2026-11-10 (metadati per la ricerca)

- GitHub: descrizione in italiano, homepage su PyPI e 20 topic (erano vuoti). `pyproject.toml`: stessa descrizione, 9 keyword, 3 classifier, link `Homepage` e `Changelog`; su PyPI arrivano con la prossima release.

## 2026-11-10 (README: prompt per agenti)

- Nuova sezione `Agent quickstart`, secondo START-001 di agent-ready-data-tools: un prompt da incollare che controlla cosa c'è già, chiede conferma solo per ciò che manca, arriva a una prima ricerca reale e dichiara evidenze, fallback e lingua.

## 2026-11-10 (README: stato)

- Il banner diceva ancora `v2.0` con il pacchetto alla 3.15.0: ora `v3.x`.

## 2026-11-08 (skill: territorio nominato, filtro per bbox)

- La skill filtrava per stringa o per ente anche quando la domanda nominava un luogo. Elevazione e ortofoto in provincia di Palermo: `--q palermo` 0, `--ipa r_sicili` 0, con il bbox 45. Ora il territorio nominato va su `--bbox`, con il riquadro da confini-amministrativi.it (dati ISTAT); Nominatim resta per frazioni e località.

## 2026-11-08 (temi INSPIRE per gli agenti)

- `discover --what search_params` spiega `inspire_theme` e `inspire_cluster`; `lucene_fields` avverte che `INSPIRETheme_s` è il valore come scritto nella scheda. Nella skill: per chi esplora senza idee chiare si parte dall'albero dei temi, e la ricetta dei WMS per tema usa `--inspire-theme`.

## 2026-11-08 (link GeoLibre per tema: tolta la nota)

- Plugin 0.5.3 nel registro dalle 11:20 UTC (opengeos/geolibre-plugins#143): ogni tema cerca tutte le forme, anche con `rndtTheme`. Tolta da `geolibre_search_url` la nota «solo il nome italiano». I cluster nel plugin non si fanno: `--inspire-cluster` e i temi multipli restano in `untranslated`.

## 2026-11-08 (3.15.0: temi e cluster INSPIRE)

- **PR #51** mergiata in rebase: Greptile verde, nessun commento.
- **Vocabolario IPA non rigenerato**: due tentativi fermati da `httpx.ReadTimeout` durante la scansione del catalogo. Resta quello del 2026-11-02 (183 codici, 23.753 schede), valido.
- **README**: sezione «Cosa aggiunge la CLI al geoportale», con ciò che manca nel modulo del sito, ciò che lì richiede la sintassi di ricerca (con la query equivalente) e ciò che è più comodo da programma.
- **Note di rilascio**: da questa versione aprono con un testo per chi usa l'applicazione senza scrivere codice.

## 2026-11-08 (temi e cluster INSPIRE)

- **Origine**: pagina https://www.dati.gov.it/geodati (9 cluster, 34 temi). La CLI i temi li usava solo a mano con `--q`.
- **`--inspire-theme` e `--inspire-cluster`** su `search` e `footprints`, `search(inspire_theme=, inspire_cluster=)`, `discover --what inspire_themes`, `inspire_tree()`. Si interviene solo sulla ricerca, l'output resta quello del RNDT. Valgono solo equivalenze certe: italiano, inglese, codice, grafie osservate.
- **Scansione di 23.801 schede**: `INSPIRETheme_s` ha 104 valori per 34 temi. Solo nome italiano 18.626 schede, tutte le forme 20.713 su 20.740 dataset e serie. Requisito 1.4: 18.447 conformi, 2.268 no, concentrate in 53 enti. Dettagli in `knowledge/api/known-issues.md`.
- **Verificato dal vivo**: totali della libreria uguali alla scansione per tutti i 34 temi e i 9 cluster, 0 differenze. 349 test, ruff e mypy puliti.
- **Link GeoLibre**: un solo tema → `rndtTheme` con nota (il plugin cerca solo il nome italiano); più temi o cluster → `untranslated`. Avvisata la sessione del plugin.
- **AgID**: bozza sui temi in Gmail, thread «Alcune osservazioni», non inviata.

## 2026-11-02 (3.14.0: geolibre_map_url per WMS nazionali con prova in EPSG:3857, CORS dei WMS)

- **PR #50** mergiata in rebase: Greptile al primo giro un rilievo (PNG troncato prima di IHDR accettato come tile), corretto; secondo giro «no new actionable issues». Vocabolario IPA rigenerato prima del rilascio (263 s): 183 codici (prima 182), 23.753 schede. Skill rndt-explorer 3.13.2 (`references/browser-links.md`).

- **Origine**: la sessione openrndt-geolibre segnala `crs=` di GeoLibre (#3309, già su web.geolibre.app) per i WMS solo nazionali. Fra i 2889 link WMS https dei primi 5000 record con «wms» ci sono 7 schede su 4 host con CORS e layer senza EPSG:3857, ma tutte rispondono anche a una GetMap in 3857: il server riproietta. `crs=` quindi non serve al link.
- **Prova in EPSG:3857**: porting di `prepareWms`/`probeGetMapUrl`/`testTile` del plugin (0485673), regola confermata dalla sessione del plugin. Una GetMap 64x64 per servizio, solo se un layer non dichiara 3857; vale un'immagine 64x64 con CORS. Il plugin, se la prova fallisce, aggiunge il layer nel CRS nazionale anche in web, dove resta vuoto: difetto del plugin, la CLI resta su «solo 3857».
- **CORS dei WMS** (decisione dell'utente): prima non si controllava; ora dal GetCapabilities letto con `Origin`, nessuna chiamata in più. Senza CORS niente link.
- **Verificato dal vivo**: `get` dà il link per l'ortofoto 2015 della Lombardia, il PAI della Sicilia ed Edifici 3D di ARPA Piemonte; catasto AdE `null`. La Bassa Romagna passa la prova ma resta `null`: scheda di tipo service con 5 layer, nessuno nominato nei link. 329 test.

## 2026-11-02 (3.13.0: license anche dai vincoli d'uso)

- **Pubblicata**: tag `v3.13.0`, GitHub Release, PyPI. Reinstallazione da PyPI con `==3.13.0` riuscita. Smoke test sulla CLI da PyPI: le tre ortofoto AGEA con `open=false` e `license` `…/licence/CC_BY_4_0`.

- **PR #49** mergiata in rebase: Greptile al primo giro «no actionable issues», nessun commento. Vocabolario IPA rigenerato prima del rilascio (267 s): identico, 182 codici, 23.747 schede.
- **Harvest verso dati.gov.it**: criterio (filtro CSW `OpenData=true`, esclusi `age_D*`, `c_d612*` e le categorie HVD) e licenza CC BY 4.0 unica anche per schede IODL 2.0 e CC BY-NC-ND, in `knowledge/api/known-issues.md`. Non stabilito se la mette il convertitore GeoDCAT-AP_IT o il harvester.

- **Origine**: Andrea Nelson Mauro chiede se openrndt arriva alle ortofoto AGEA. Le trova (`search --ipa agea -q ortofoto`, tre voli 2022-2024, WMTS EPSG:3857 con CORS), ma dava `license: null`: AGEA dichiara CC BY 4.0 solo in `apiso_OtherConstraints_s` (URI licenze EU), `isOpendata` vuoto. Stesso caso del DUSAF (#28).
- **Decisione dell'utente**: si arricchisce solo `license`; `open` resta legato a `isOpendata` come in #28.
- **Regola stretta**: URL Creative Commons, URI licenze EU, «Creative Commons», sigle CC BY/CC0/CCBY, IODL, ODbL, opendatacommons. Escluse le frasi sull'accesso e gli URL generici di «licenze» (es. pagina Emilia-Romagna sull'uso ristretto). Su 6.944 schede con `apiso_OtherConstraints_s` e senza `isOpendata`, 3.105 ottengono una licenza.
- **Verificato dal vivo**: le tre ortofoto AGEA e DUSAF 2024 con `open=false` e `license` CC BY 4.0, anche in `get`. 322 test.

## 2026-11-01 (3.12.0: geolibre_map_url, WMTS in --layers, fileid)

- **Pubblicata**: tag `v3.12.0`, GitHub Release, PyPI. Reinstallazione da PyPI con `==3.12.0` riuscita. Smoke test sulla CLI da PyPI: `get agea:OI:ORTOIMMAGINI:m004` dà `geolibre_map_url` con `~wmts~AgEA_Ortofoto_AgEA_2022`, `--xml` dal fileid restituisce la scheda, `resources --layers` sulla Lombardia 2024 dà la nota «solo EPSG:7791».
- **Richiesta dalla sessione openrndt-geolibre**, per conto dell'utente: un link GeoLibre web con il layer della scheda già sulla mappa. Decisioni dell'utente: in `get` sempre (`--no-map-link` per saltare la rete), niente `search --map-links`, CORS provato su una tile, ArcGIS (#33) dopo, rilascio subito.
- **Parte offline in `search` scartata**: solo ~41 schede hanno `LAYERS=` nei link (`links_s:*layers=*`), quasi tutte `http://` e in EPSG:25833/4326, che GeoLibre web non ridisegna. Un link senza verifica sarebbe stato quasi sempre sbagliato.
- **WMTS portato dal plugin 0.5.0** (`src/rndt/wmts.ts`, `wantedLayer`, `upgradeToHttps`), per avere le stesse regole. Bolzano (MapProxy, `EPSG_3857` con id `00`, `01`) è scartato come nel plugin: nell'analisi dei WMTS mandata alla sessione del plugin lo avevo contato fra i disegnabili.
- **Analisi dei WMTS nel RNDT** (2026-11-01): 795 schede, 81 endpoint, 12 host; il GeoWebCache del Veneto da solo ne copre 667. 17 servizi ArcGIS ARPA Piemonte rispondono 499 «Token Required».
- **AGEA ImageServer**: `exportImage` dà la scacchiera a ogni zoom, le tile in cache (WMTS) danno l'ortofoto: per queste schede il link giusto è il WMTS.
- **fileid ≠ `_id`** sulle ortofoto AGEA: `get` e `search --id` ora risalgono all'`_id`.
- **Prova dal vivo in GeoLibre web** (plugin 0.5.0, nel registro dal 2026-11-01, browser headed con WebGL): il `geolibre_map_url` AGEA apre l'ortofoto su Siena, quello di Bolzano il WMS CIR con la mappa inquadrata sul layer.
- **PR #47** (chiude #46), merge in rebase dopo tre giri di Greptile: quattro rilievi, tutti corretti. `--xml`/`--html` col fileid (500/501 dal server), `NaN` nelle griglie WMTS che fermava `get`, redirect sulla tile di prova che saltava il controllo CORS, e un errore del server su `--xml` che diventava «non trovato». Ultimo giro: «no outstanding findings».
- **Vocabolario IPA rigenerato** prima del rilascio (266 s): 182 codici (prima 179), 23.747 schede.
- **GeoLibre 3.5.0** disegna la mappa in altri CRS (anche EPSG a scelta): lì vanno WMS, ArcGIS export, GeoJSON e immagini, non XYZ/WMTS/vector tile né probabilmente i COG (deck.gl). Il CRS è una preferenza, non un parametro del link: `geolibre_map_url` resta su Web Mercator. Idea in `docs/future-ideas.md`.

## 2026-10-10 (rilascio 3.11.0, skill 3.12.0)

- **Pubblicata**: tag `v3.11.0`, GitHub Release, PyPI. Reinstallazione da PyPI con `==3.11.0` riuscita. Smoke test sulla CLI da PyPI: `discover --what ipa --match "comune di palermo"` → `c_g273`, `L6`, 0 schede; `--org "comune di palermo"` lo propone nei suggerimenti.
- **Workflow `ipa-registry` a mano** dopo il merge della PR #45: `ipa-enti.csv` in `data-ipa` con `categoria` e `nome_categoria`, 23.757 enti, 53 categorie, sha256 verificato.
- **Vocabolario rigenerato dalla release** (254 s): `ipa.json` identico; il gzip cambiava solo per i fine riga, CRLF nella release e LF nella copia letta con `read_text`. Normalizzati nello script (test), il gzip è uguale a quello del merge.

## 2026-10-10 (issue #44, anagrafica IPA nel pacchetto e categoria)

- **Categoria**: nel file degli enti IPA i campi tipologici sono cinque (`Tipologia` 5 valori, `Codice_Categoria` 53, `Codice_natura` 40 ma solo su 10.280 enti e senza descrizioni, `Codice_ateco`, `Ente_in_liquidazione`); il nome della categoria sta in `categorie-enti` e la sua `Tipologia_categoria` coincide con `Tipologia` per tutti gli enti. Tenuti codice e nome della categoria.
- **Decisioni dell'utente**: anagrafica nel pacchetto in gzip (397 KB), rigenerata a ogni release con il vocabolario; ripiego anche per `--org`; `--match` non cerca nella categoria.
- **Ordine del ripiego**: prima per peso della categoria nel RNDT (somma delle schede del vocabolario), poi per nome. In ordine di codice `--org palermo` proponeva un ordine professionale, un ATO e un'accademia; ora Comune di Palermo, Città metropolitana, AMAT.
- Vocabolario rigenerato con l'anagrafica nuova (scansione completa, 271 s): conteggi identici, due campi in più per voce.

## 2026-10-10 (README, ente dal codice IPA)

- **README**: nella «Ricerca per ente» la via consigliata è il codice IPA (`discover --what ipa --match`, poi `--ipa`), `--org` la seconda; esempio Torino `c_l219` 269 schede, come `--org`. Aperta la #44: su `--match` senza risultati ripiego sull'anagrafica IPA (Palermo `c_g273`, 0 schede, oggi elenco vuoto).

## 2026-10-10 (rilascio 3.10.0, skill 3.11.0)

- **Pubblicata**: tag `v3.10.0`, GitHub Release, PyPI. Reinstallazione da PyPI con `==3.10.0` riuscita. Smoke test sulla CLI da PyPI: `--ipa r_sardeg --geolibre-link` dà `rndtIpa=r_sardeg`, Arpae per esteso dà `rndtOrg` tra virgolette.
- **3.10.0**: nel link di ricerca GeoLibre `--ipa` → `rndtIpa` (#42) ed ente con la virgola tra virgolette (#40), PR #43 in rebase. Vocabolario IPA rigenerato prima del rilascio (23.883 schede, 272 s): identico a quello della 3.9.0, 179 codici, 166 nell'Indice PA.

## 2026-10-10 (#40 e #42, link di ricerca con il plugin 0.3.12)

- **Registro di GeoLibre**: opengeos/geolibre-plugins#105 mergiata alle 11:13 UTC, openrndt-geolibre 0.3.12 (avviso della sessione del plugin, verificato su `plugin-registry.json`).
- **Link di ricerca**: `--ipa` → `rndtIpa` (#42); ente con una virgola in `rndtOrg` tra virgolette doppie, via la nota (#40).
- **Prova dal vivo** (agent-browser headed con WebGL, plugin 0.3.12 dal registro): `rndtIpa=r_sardeg` 766, Arpae per esteso tra virgolette 383, gli stessi numeri della CLI. In headless la mappa di GeoLibre non si apre («Map failed to render»), nemmeno con i flag swiftshader: serve `--headed`.

## 2026-10-10 (skill 3.10.1, enti dal codice IPA)

- **Skill**: per un ente prima il codice IPA (`discover --what ipa --match`, `--ipa`), poi `--org`. `search-syntax.md` consigliava come robusta `apiso_Identifier_s:r_sicili*`, che distingue le maiuscole (con `pcm` 0 su 731) e non ha i due punti: ora la forma Lucene indicata è quella di `--ipa`. Esempi verificati dal vivo: `--match siciliana` → `r_sicili`, 62 schede con `--ipa` e con la regex.

## 2026-10-10 (rilascio 3.9.0, skill 3.10.0)

- **Pubblicata**: tag `v3.9.0`, GitHub Release (Latest), PyPI. Reinstallazione da PyPI con `==3.9.0` riuscita al secondo tentativo. Smoke test sulla CLI da PyPI: `--ipa r_sardeg` 766, `--ipa pcm` 731, `discover --what ipa --match arpae` → `arpa` (vocabolario del 2026-10-10), `--org arpae` suggerisce `--ipa arpa`.
- **3.9.0**: `--ipa` sul codice IPA del prefisso, vocabolario offline (`discover --what ipa`), anagrafica IPA mensile nella release `data-ipa` (#38, PR #41). Vocabolario rigenerato prima del rilascio con la scansione completa (23.883 schede, 299 s, nessun nuovo tentativo) e i nomi dalla release `data-ipa`: identico a quello del merge, 179 codici, 166 nell'Indice PA. Primo run del workflow `ipa-registry` a mano: release `data-ipa` creata (pre-release), 23.757 enti, sha256 verificato.

## 2026-10-10 (issue #38, codici IPA)

- **Scansione dell'intero catalogo** (`tmp/scan_prefissi.py`, 23.883 schede su 23.883, id distinti, 316 s, 1,2 GB): 179 prefissi in minuscolo, 166 codici IPA validi; 13 no per 23 schede (12 ARPAV con id senza codice, 11 `istgemil`). 2.084 schede con maiuscole nel prefisso: `PCM` 731 e `pcm` 0, Sardegna `R_SARDEG` 404 e `r_sardeg` 362. Il prefisso tiene insieme le grafie dell'ente (`arpa_ve` 245 con tre nomi) e trova le 192 schede senza `EnteResponsabile_s`.
- **`--ipa`** con le classi di lettere su `apiso_Identifier_s`, come `--org`; più codici in OR. **Vocabolario** nel pacchetto (`src/openrndt/data/ipa.json`, 39 KB) e `discover --what ipa --match`. Suggerimento del codice su zero risultati di `--org`.
- **Anagrafica IPA**: decisione dell'utente, niente commit nel repo ma una release fissa senza versione (`data-ipa`) aggiornata ogni mese dal workflow `ipa-registry.yml`, con verifica prima di sostituire l'asset (intestazione, almeno 20.000 enti, codici validi e distinti). Codice, nome, acronimo: 23.757 enti, 5.531 con acronimo, 1,25 MB.
- **Proposta al plugin**: ondata/openrndt-geolibre#54, un filtro per codice IPA (`rndtIpa`). Nel link della CLI `--ipa` resta fra i filtri non tradotti.

## 2026-10-10 (rilascio 3.8.0, skill 3.9.0)

- **Pubblicata**: tag `v3.8.0`, GitHub Release, PyPI. Reinstallazione da PyPI con `==3.8.0` riuscita al secondo tentativo (indice non ancora propagato al primo). Smoke test sulla CLI da PyPI: `--geolibre-link` dà il link della #27 carattere per carattere, `--org avepa` un `rndtView` sul Veneto con `--sort relevance` elencato su stderr, `--format json` con `geolibre_search` subito dopo `total`. Informata la sessione del plugin su parametri scritti, versioni minime e riquadri AVEPA.
- **3.8.0**: link GeoLibre per l'intera ricerca, `search --geolibre-link` e `geolibre_search` nel JSON (#27, PR #39); `results_bbox` raddrizza i riquadri invertiti (AVEPA). Nella skill «CLI successiva alla 3.7.0» diventa «dalla CLI 3.8.0».

## 2026-10-10 (issue #27, link GeoLibre per la ricerca intera)

- **`search --geolibre-link` e `geolibre_search` nel JSON**: tabella di traduzione rivista sul plugin 0.3.8 (`url-params.ts`). Novità rispetto al piano del 9 ottobre: `--data-category` passa come `rndtKeywords` (planningCadastre 11.731 in entrambi), `--bbox-crs` accetta solo WGS84 quindi il riquadro passa sempre, il plugin ha un solo intervallo di date (con `--updated-*` le date di pubblicazione restano fuori), in `all` il plugin escapa una `q` Lucene (`rndtMode=lucene`).
- **Confronto dal vivo** (sessione del plugin, Chrome headless, 0.3.8 del registro): cinque link, 1419 / 15 / 180 / 571 / 8069, tutti uguali alla CLI.
- **Virgola nel nome dell'ente**: Arpae per esteso, CLI 383, plugin 515 (la virgola diventa un elenco in OR). Corretto nel plugin, ondata/openrndt-geolibre#51 (b7224fb, uscirà con la 0.3.9): un nome tra virgolette resta uno. La CLI lo metterà tra virgolette quando la 0.3.9 è nel registro; fino ad allora una nota. È l'unico ente con una virgola, 383 schede.
- **Skill 3.9.0**: `references/browser-links.md` con i tre link e i limiti; in `SKILL.md` i due paragrafi su `geolibre_url` e `--layers` diventano un rimando.

## 2026-10-10 (rilascio 3.7.0, skill 3.8.0)

- **Pubblicata**: tag `v3.7.0`, GitHub Release, PyPI. Subito dopo l'upload `/pypi/openrndt/json` dava già 3.7.0 ma la prima `uv tool install openrndt==3.7.0` è fallita con «unsatisfiable» (indice non ancora propagato); riuscita al tentativo successivo. Smoke test sulla CLI da PyPI: `--org "regione piemonte"` 613, `org` «Regione Piemonte» sulla scheda PRAE, `--org csi` con l'avviso sulle 272 schede fra i contatti.
- **3.7.0**: `--org` sull'ente responsabile con il filtro del plugin, `org` negli output dall'ente responsabile, avvisi su zero risultati con nome per esteso e schede dove l'ente è fra i contatti (#23, PR #36). Cambia il risultato di `--org`: avviso in testa alla sezione del CHANGELOG.

## 2026-10-10 (issue #23, `--org` sull'ente responsabile)

- **`--org` fa il «contiene» case-insensitive su `EnteResponsabile_s`**, porting di `containsIgnoreCase` del plugin: stessa stringa di `tests/fixtures/queries.json` per «regione piemonte». Dal vivo: Piemonte 363 → 613, Veneto 527 → 758, Roma Capitale 20 → 19; `footprints --org` dà gli stessi totali.
- **`org` negli output dall'ente responsabile** (`record_org`, nuova in libreria): con il filtro nuovo `--org "regione piemonte"` mostrava righe con `org: "CSI Piemonte"`. La issue diceva che l'output usava già `EnteResponsabile_s`: era falso, l'output usava `apiso_OrganizationName_txt`.
- **Le sigle danno 0** (non misurato nella issue): `arpae` 394 → 0, `csi` 272 → 0, `arpa piemonte` 6 → 0. La ricerca esplorativa su zero risultati ora cerca il token sul campo del contatto e propone il nome per esteso. `csi` ha meno di quattro lettere e non fa partire la ricerca esplorativa: l'avviso dice «nessun ente somiglia».
- **Avviso per chi compila o distribuisce** (`--org csi`): se `--org` da solo dà zero e il nome compare in `apiso_OrganizationName_txt`, l'avviso dà il numero di schede e la query (`csi` 272). Una chiamata in più per verificare che lo zero non venga da un altro filtro. CSI Piemonte non è mai ente responsabile: nelle 280 schede che lo citano è contatto del metadato in 272, distributore in 82, autore in 6 (ruoli letti dall'XML). Il campo `apiso_ResponsiblePartyRole_txt` esiste, ma con un ruolo per scheda che non sempre è quello di CSI (`author` 10 contro 6 dall'XML). Le 249 schede della Regione Piemonte perse dal vecchio `--org` hanno tutte «CSI Piemonte» in `apiso_OrganizationName_txt`.
- **Grafie diverse dello stesso ente**: «Città metropolitana di Torino» 244 e «Città Metropolitana di Torino» 3 in `EnteResponsabile_s`; `--org` le trova insieme (247). Annotato in `known-issues.md`.

## 2026-10-10 (slash in `q` Lucene)

- **`known-issues.md`: lo slash in una `q` Lucene va escapato**, altrimenti l'API risponde 500 (`links_s:*rest/services*` 500, `links_s:*rest\/services*` 1.728). In `all`/`any` la CLI lo escapa già; in Lucene passa intatto. Trovato cercando schede ArcGIS REST in https per openrndt-geolibre#49.

## 2026-10-09 (rilascio 3.6.0)

- **Pubblicata**: tag `v3.6.0`, GitHub Release, PyPI (`/pypi/openrndt/json` a 3.6.0 al primo controllo). CLI reinstallata da PyPI con `==3.6.0`; smoke test dal vivo `resources r_emiro:2022-03-11T113115 --layers`: un layer, `Agea2020_RGB`, con `geolibre_url` e `rndtLayer`. Issue #30 e #32 già chiuse.
- **3.6.0**: `resources --layers` (#30) e trattino isolato in `--q` (#32). Rilasciata dopo il merge di opengeos/geolibre-plugins#101: nel registro c'è openrndt-geolibre 0.3.7, `rndtLayer` richiede la 0.3.5.

## 2026-10-09 (issue #30, `resources --layers`)

- **`resources --layers`**: legge le GetCapabilities di ogni WMS della scheda e restituisce un elemento per layer con `geolibre_url` che usa `rndtLayer=<id>~wms~<nome>` (plugin 0.3.5). Dal vivo l'AGEA 2020 RGB dà il link della issue carattere per carattere. Sostituisce `--check`.
- **Regole copiate dal plugin** per non produrre link che falliscono in silenzio: un servizio per base URL (solo parametri di operazione tolti, `?map=` resta), CRS secondo `crsOf`/`pickWmsCrs` (anche i layer solo UTM), primo servizio che elenca il nome, DOCTYPE e prefissi non dichiarati riparati. `https` preferito se la scheda dichiara entrambi, nota per i servizi solo `http://`, CORS non controllato, encoding letto dalla dichiarazione XML. ArcGIS REST rimandato alla #33.
- **Libreria**: `geolibre_url(id, layers=…)`, esportate `list_layers`, `parse_wms_capabilities`, `wms_layer_crs`, `capabilities_url`, `service_base_url`, `extract_resources`, `check_resources`. Fixture reali in `tests/fixtures/wms_caps_*.xml`.
- **Release** solo dopo il merge di opengeos/geolibre-plugins#101 (plugin 0.3.6 nel registro).

## 2026-10-09 (issue #32, trattino isolato in `--q`)

- **In `all`/`any` scartate le parole senza lettere né cifre**: il ` - ` di un titolo incollato diventava `\-` in AND e dava 0 risultati. Dal vivo «DTM LiDAR con risoluzione a terra 1 metro - Regione Sicilia» passa da 0 a 1 scheda. `lucene` e le `q` con sintassi Lucene invariate; una `q` di soli segni è un errore.

## 2026-10-09 (idee da arcpi)

- **Due idee in `docs/future-ideas.md`** da mraad/arcpi: ricette con la libreria Python nella skill (`references/chaining.md`, equivalente del codemode) e un riferimento ordinato per sintomo → causa → cosa fare (come il suo `errors.md`).

## 2026-10-08 (issue #28, licenze e `isOpendata`)

- **#28 trattata come difetto a monte**: `open` resta legato a `isOpendata`, che è la definizione di RNDT (pagina API «Se non vuoto è un opendata», filtro «Dati aperti» del form → `_exists_:isOpendata`). Commento sulla issue con il caso DUSAF: la licenza c'è nel blocco INSPIRE `useConstraints`/`otherConstraints`, ma su 12 schede a caso `isOpendata` viene da `useLimitation` o da una parola chiave «open data», mai da lì. 2.979 schede CC senza `isOpendata`, Lombardia 0 su 461 (418 CC).
- **Email a Rotundo** (thread «Alcune osservazioni…», 07:48): chiesto se `isOpendata` lo ricava RNDT in harvesting e con quale regola. Se sì, la mappatura sbaglia e si valuta una riclassificazione nostra. Aggiornati `known-issues.md` (riga licenze e punto 6) e la riga del form in `advanced-search-form.md`, cambiato dal 26 settembre.
- **`isOpendata` quasi certamente ricavato da RNDT**, solo per dataset e serie: parola chiave «open data»/«opendata» → 7.555 dataset/serie su 7.555 con `isOpendata`, 0 servizi su 2.022 (0 su 3.163 in tutto). Stessa misura di openrndt-geolibre#33 del 2026-10-07. Aggiunta a `known-issues.md` e alla #28; la conferma resta ad AgID.

## 2026-10-04 (rilascio 3.5.0, skill 3.6.0)

- **README: sezione sul plugin openrndt-geolibre** in fondo, prima dei riferimenti: cos'è, cosa fa, come provarlo in GeoLibre web e Desktop, il legame con `geolibre_url`. Il repo del plugin ora è pubblico. Aperta #27 per il link a una ricerca intera.
- **Pubblicata**: PR #26 mergiata in rebase dopo tre giri di review di Greptile (un rilievo, `results` non lista, corretto), tag `v3.5.0`, GitHub Release, PyPI. Issue #24 chiusa a mano: «Chiude #24» nel corpo della PR non è una parola chiave di GitHub, serve «Closes». Smoke test sulla CLI reinstallata da PyPI: `geolibre_url` presente in `get`, `compact` e JSON. Subito dopo l'upload `/pypi/openrndt/json` dava ancora 3.4.0 per la cache, mentre `/pypi/openrndt/3.5.0/json` e l'installazione con `==3.5.0` erano già a posto.
- **CLI 3.5.0**: `geolibre_url` accanto a `url` in tutti gli output (#24, PR #26). Provato in locale prima del rilascio. Il link con l'id codificato (`%3A`) è stato verificato nel browser su web.geolibre.app con il plugin 0.2.0: apre la scheda come la forma con `:`, anche partendo da un browser senza plugin, e lo Share del plugin produce lo stesso formato (report in `openrndt-geolibre/tmp/web-test/report.md`, caso 12). Dallo stesso test è nata ondata/openrndt-geolibre#33 (chip di tema e open data mostrati con Services).

## 2026-10-04 (issue #24, geolibre_url)

- **`geolibre_url` in tutti gli output con `url`**, costruito da una sola funzione `geolibre_url()` accanto a `record_url`, id codificato (`c_l219:…` → `c_l219%3A…`). Su richiesta anche nel JSON di `search`: `search()` aggiunge la chiave a ogni risultato, unica aggiunta al payload grezzo dell'API. Colonna anche nei profili `gis` e `qgis`; esce dalla tabella come `url`. Trovato strada facendo: un payload JSON non oggetto mandava in errore il ciclo prima del controllo della CLI, ora resta intatto. 5 test nuovi (187 in tutto). Verificato dal vivo sulla CLI locale: stesso indirizzo in `get`, `compact`, JSON e `footprints` per `c_l219:a883ab12-…`.
- `find`/`index` non toccati: stanno su `hybrid-search`, il campo va aggiunto lì quando si riprende l'ibrido.

## 2026-10-04 (rilascio 3.4.0, skill 3.5.0)

- **Pubblicata**: [PR #25](https://github.com/ondata/openrndt/pull/25) mergiata in rebase dopo due giri di review di Greptile (fuzzy/boost e `q_mode` senza `q` corretti, `carta (geologica)`/`EPSG:4326` lasciati come Lucene per scelta), tag `v3.4.0`, GitHub Release, PyPI. Smoke test sulla CLI reinstallata da PyPI (`uv tool install openrndt==3.4.0 --reinstall --no-cache`): `copertura del suolo` 1.415, `catasto AND siciliana` 1, `catasto -siciliana` 8.852, `catasto~1` 8.859, `--q-mode any` 8.915, `--q-mode boh` esce 2.
- **CLI 3.4.0**: `--q-mode` con AND di default, e il passaggio intatto delle query con operatori booleani ed esclusioni. Contiene solo questo: la ricerca ibrida (`index`, `find`) resta sul branch `hybrid-search`.

## 2026-10-04 (q-mode: operatori booleani ed esclusioni, documentazione)

- **Bug trovato prima del rilascio**: una `q` con operatori scritti a mano veniva ri-unita in AND, `catasto AND siciliana` diventava `(catasto AND AND AND siciliana)` e il server rispondeva 500; `catasto -siciliana` diventava `catasto AND \-siciliana` e dava 1 record invece di 8.852. Ora `AND`/`OR`/`NOT` (maiuscoli, parola a sé) e `-`/`+` a inizio parola fanno passare la `q` intatta, come `campo:valore`, virgolette e parentesi. Verificato dal vivo: 1, 8.915, 8.852, 63 record, come con `--q-mode lucene`; `Emilia-Romagna uso suolo` resta in AND (222). 7 test nuovi.
- **Review della PR #25**: anche fuzzy e boost (`catasto~1`, `catasto^2`) venivano escapati e perdevano significato: ora passano intatti (8.859 e 8.915 record, come con `lucene`). Un `q_mode` non valido senza `q` veniva ignorato e la chiamata tornava l'intero catalogo: ora è un errore (uscita 2). `carta (geologica)` ed `EPSG:4326` restano trattati come Lucene: è il comportamento documentato, e prima della 3.4.0 era lo stesso.
- **Documentazione allineata**: skill 3.5.0 (il testo libero è in AND, nelle query Lucene lo spazio resta OR e serve `AND` esplicito; compatibilità CLI >= 3.4.0), `references/search-syntax.md`, `discover --what search_params`, `knowledge/cli/search.md` e `footprints.md`, `knowledge/library/python-api.md`, `known-issues.md`, README.

## 2026-10-03 (q con AND di default, --q-mode)

- **Fix query-building di `search`/`footprints`**: il testo libero di `--q` andava al motore invariato e il default OR di Lucene faceva matchare l'intero catalogo per query multi-parola comuni (`"copertura del suolo"` → 23.820 record, verificato live; `title:(copertura AND suolo)` → 44). Ora le parole sono unite in AND (default `all`), con escape dei caratteri speciali e wildcard `*`/`?` preservate, sul modello di `textClause` del plugin openrndt-geolibre. Nuovo flag `--q-mode all|any|lucene`; una `q` che contiene già sintassi Lucene (`:`, virgolette, parentesi) passa intatta in ogni modalità, per retrocompatibilità con `keywords_s:VAL`. Live: default 1.415, `any` 23.820, `keywords_s:planningCadastre` 11.728. Verificato anche il quadro generale: `zzzzqqqq` → 0 (il full-text filtra davvero, diagnosi precedente errata), `fabbricati` 138 vs `edifici` 1.007 (sinonimi disgiunti → serve il motore ibrido locale, piano in `docs/hybrid-search-plan.md` da scrivere).

## 2026-10-03 (riverifica delle segnalazioni ad AgID)

- **Terza riverifica completa, catalogo a 23.875**: nessun punto ha cambiato stato rispetto al 4 e al 22 settembre, cambiano solo i conteggi (esempio CSW §2.2.1 830, licenze 16.830 / 10.584 / 3.821 / 14.151, pubblicati nel 2024 356). Pagina REST ferma al 31/07/2026, guida CSW ancora v1.0, nessuna mail nuova di Rotundo dopo il 4 settembre. `docs/segnalazioni-rndt-agid.md` e il docx aggiornati al 3 ottobre; tabella in `knowledge/api/known-issues.md` allineata. Prossima riverifica: prima settimana di novembre.
- **`sort=title` nudo ora risponde 500** invece di 400, stesso errore Fielddata; `title:asc|desc` funziona.
- **`updated` = `sys_modified_dt`** confermato su 5.600 record; che sia «la data di indicizzazione» nel documento è ora un'ipotesi. Nuovo blocco di scritture: 3.724 record con `sys_modified_dt` al 1°-2 ottobre (p_TN, r_lombar fra gli altri, metadato non toccato), accanto ai 19.007 del 25-26 aprile. Una richiesta `num=5000` con `_source` completo ha risposto «Search error: Java heap space»: per le analisi in blocco usare pagine piccole.
- WMS senza CORS: campione non rimisurato; Agenzia delle Entrate, ARPA Veneto e Regione FVG ancora senza `Access-Control-Allow-Origin`.


## 2026-10-02 (estensioni dichiarate sbagliate)

- **Estensioni sbagliate nei metadati**: classificati i `bbox` di tutti i 23.852 record. 110 non intersecano l'Italia (Comune di Capannori 100, in Etiopia; scambi latitudine/longitudine 6; 1 corretto, OGS in Antartide), 39 hanno ovest maggiore di est (AVEPA 35), 25 di enti locali dichiarano l'Italia o il mondo intero. La ricerca per area non trova i primi (Capannori in Toscana: 0 su 100), trova i secondi (AVEPA in Veneto: 35 su 35). Documentato in `knowledge/api/known-issues.md` (qualità dei dati); analisi in openrndt-geolibre#13.


## 2026-09-26 (form Ricerca Dettagliata, CSW e GeoLibre, verso un pannello RNDT)

- **Nuovo `knowledge/api/advanced-search-form.md`**: come la Ricerca Dettagliata del geoportale traduce ogni campo in una query per la REST, ricavato dal codice della pagina (`adaptSerialize`). Il form non ha un'API propria: passa da un proxy PHP alla stessa `rest/metadata/search`. «Testo» è Lucene grezzo, non una frase esatta; le aree amministrative sono rettangoli EPSG:3857 in tre JSON statici (il file dei comuni pesa 7,3 MB).
- **Issue #9 probabilmente corretta a monte**: il codice attuale filtra sul solo campo data scelto e con «Considera valori vuoti» aggiunge `OR (NOT _exists_:campo)`; sulla REST il caso dell'issue dà 111 invece di 15. Non riprovato nell'interfaccia: l'issue resta aperta.
- **CSW**: `constraint` in KVP ignorato anche con la richiesta del client CSW di GeoLibre (23.831 per qualunque termine), ma `q=` in GET filtra (1.129 per `idrografia`, come la REST). Riga aggiornata in `known-issues.md`.
- **`--org` perde record**: `apiso_OrganizationName_txt` include l'ente del contatto del metadato; per la Regione Piemonte dà 363 contro i 612 di `EnteResponsabile_s` (249 record hanno come contatto CSI Piemonte). Documentato in `known-issues.md` con l'alternativa per espressione regolare case-insensitive su `EnteResponsabile_s`, già usata dal plugin, e misurato su 14 enti. CLI non ancora cambiata: issue #23.
- **Plugin `openrndt-geolibre` 0.1.0-alpha.1** (repo privato `ondata/openrndt-geolibre`): pannello di ricerca sul RNDT per GeoLibre, con aggiunta di WMS e WFS. La fixture `tests/fixtures/queries.json` del plugin è pensata come oracolo comune con openrndt. Due fatti utili anche qui: `INSPIRETheme_s` vuole le etichette italiane del registro INSPIRE (verificate tutte e 34), e il firewall del RNDT risponde 500 "App offline" allo user agent `HeadlessChrome`.
- **GeoLibre**: nessun supporto specifico per INSPIRE, ma un client CSW 2.0.2 generico. Per sfogliare RNDT la strada è un plugin esterno (template ufficiale, marketplace con plugin simili); mancano all'API dei plugin `crs` per il WMS, un aiuto per il WFS e l'apertura di «Add Data» già compilato. Piano in `tasks/todo-geolibre-rndt-panel.md`.

## 2026-09-26 (skill 3.4.7: WMS senza EPSG:3857 in GeoLibre 3.1.0, issue #20)

- **`references/geolibre.md`, punto B.4 riscritto**: da GeoLibre 3.1.0 (PR opengeos/GeoLibre#2562) la desktop mostra un WMS senza `EPSG:3857` se `add_ogc_layer` riceve `crs` con un CRS geografico che il layer espone (`EPSG:4326`, `EPSG:4258`, `EPSG:6706`, `CRS:84`); i CRS proiettati sono rifiutati. Web, `export_html` e l'Add Data dell'app restano su `EPSG:3857`. Provato sul catasto di Desenzano: particelle e fabbricati in `EPSG:6706` combaciano con il GeoJSON del WFS.
- **Campione RNDT**: un endpoint WMS per host (72, 54 risposte): 40 espongono `EPSG:3857`, 14 no ma hanno un CRS geografico, 0 solo proiettati. Il campo `apiso_CRS` dei metadati è il CRS del dataset, non quelli del servizio.
- **B.5**: `bounds` ora è un parametro di `add_ogc_layer`. Nuova riga di diagnosi e nota su versione minima e riavvio del server MCP.
- **Tile che mancano a macchia** (500 intermittenti del WMS catastale, di più con richieste parallele): PR opengeos/GeoLibre#2685 con i nuovi tentativi sulle 5xx, issue opengeos/GeoLibre#2684.

## 2026-09-23 (skill 3.4.5-3.4.6: niente geocodifica di indirizzi per search, issue #21)

- **«Da un toponimo al bbox»**: Nominatim solo per comune, frazione o località, non per indirizzi. Caso dalla #21: `Via Padre Annibale Maria di Francia 17, Desenzano del Garda` non si trova perché in OSM la via è senza «Maria»; il civico mancante non conta (Nominatim ripiega sulla via). openrndt non è un geocoder e l'estensione dei metadati RNDT è un rettangolo grossolano (regione, provincia, comune): la scala della via non ha senso per il catalogo. Misurato: bbox della via 1184 metadati, bbox di Desenzano 2165, ma 946 dei 981 in più sono di `r_veneto`/`arpa_ve`, perché il rettangolo del comune sconfina in Veneto oltre il lago. La regola vale solo per `search --bbox`: per il WFS catastale, che si interroga solo per bbox, la via geocodificata serve.

## 2026-09-22 (README: GeoLibre consigliato, issue #19)

- **Nuova sottosezione «Vedere i dati su una mappa: GeoLibre (consigliato)»** nel README, dopo la skill: GeoLibre è citato nella fase di visualizzazione della skill ma il README non lo nominava (issue #19). Link alla pagina di download dell'app e installazione del server MCP (`uv tool install "geolibre[mcp]"`, `claude mcp add`). Presentato come facoltativo: la CLI non ne ha bisogno.

## 2026-09-22 (skill 3.4.4: WMS senza EPSG:3857, WFS catastale, issue #20)

- **`references/geolibre.md`, sezione B**: nuovo passo prima di `add_ogc_layer`, cioè controllare che il layer WMS dichiari `EPSG:3857`. Issue #20, riprodotta con geolibre 3.0.0: `add_ogc_layer` scrive sempre `SRS=EPSG:3857` e `{bbox-epsg-3857}`, e il WMS catastale dell'Agenzia delle Entrate (solo `EPSG:6706`, `EPSG:4258` e UTM) risponde 200 con un `ServiceExceptionReport`, per cui il layer resta vuoto. MapLibre non riproietta le tile raster. Corretta la parte sul CORS in desktop: dalla 2.9.0 le tile WMS passano per via nativa (PR #2169, nata dalla nostra issue #2166), quindi la tabella del 2026-08-30 è da rimisurare per le righe WMS.
- **`references/ogc-services.md`**: CRS del WMS catastale e retry sul WFS (`&_=1`), con uno snippet provato dal vivo.

## 2026-09-22 (rilascio 3.3.1, skill 3.4.3)

- **CLI 3.3.1**: contiene solo il fix del 3 settembre, cioè `get`/`resources`/`search --id` con UUID senza prefisso. La skill ne parlava già dal commit `b8dc6e6`, pur dichiarando `>= 3.3.0`: ora la skill 3.4.3 dichiara `>= 3.3.1`.
- **Issue #21 chiusa, #22 commentata** e lasciata aperta. Sulla #22 l'errore «Richiesta non valida» (HTTP 200, `ServiceExceptionReport`) del WFS dell'Agenzia delle Entrate non dipende da `MAXFEATURES`, dal feature type o dalla versione: il wrapper rifiuta alcune stringhe di richiesta, sempre le stesse per la stessa stringa. Su 20 tile di circa 3 km², 2 fallimenti in 1.1.0 e 3 in 2.0.0; ripetere con un parametro innocuo (`&_=1`) ha risolto tutti i 7 casi falliti riprovati.

## 2026-09-22 (skill 3.4.2: da toponimo a bbox, issue #21)

- **Nuova sottosezione «Da un toponimo al bbox»** nella Fase 2 della skill. Issue #21: senza indicazioni un agente ricavava le coordinate di una frazione (Morghen, Ceppo Morelli) con web search e fetch su siti aggregatori, uno in 404. Ora una chiamata a Nominatim, bbox riordinato da `[lat_min, lat_max, lon_min, lon_max]` a `xmin,ymin,xmax,ymax`, regole d'uso (1 req/s, User-Agent dell'applicazione, niente geocodifica massiva), ISTAT per il perimetro ufficiale. Verificato dal vivo: il bbox di Morghen più `"Ceppo Morelli"` trova `age:D_C478_CEPPO_MORELLI`.

## 2026-09-04 (documento unico delle segnalazioni ad AgID, riverifica completa)

- **Rotundo ha risposto** (4 settembre, due mail): nel RNDT è obbligatorio un ente `owner` con nome coincidente con IPA, verificato in caricamento, e il codice IPA è il prefisso degli id; se il titolare non è dichiarato (Bologna) il sistema non può saperlo, la questione è girata a Regione E-R. Sui punti di luglio «ci hanno lavorato». Ha chiesto il documento unico con la scaletta dei punti.
- **`docs/segnalazioni-rndt-agid.md`** → docx via Quarto con `references/reference.docx` (cartella e `docs/*.docx` in `.gitignore`). Sette punti con comando e stato, quattro osservazioni nuove (bbox malformata, `updated`, OR implicito, item 200/`found:false`), tre note sulla pagina ufficiale. Riverifica prevista nella prima settimana di ottobre.
- **Riverifica completa del 2026-09-04, catalogo a 23.741**. Risolti oltre al 4: il 5 per via documentale e la parte documentale del 2, perché la pagina «Accesso ai dati tramite API REST» è stata aggiornata il 31/07/2026 (`sort` con i soli valori reali, `dataCategory` sparito, nuovo parametro `modified=da,a`). Il 3 a metà: l'esempio §2.2.1 della guida CSW dà 824 record (era 0), il GetCapabilities dichiara i queryables apiso dell'Allegato A e funzionano (nomi case-sensitive: `apiso:title` sì, `apiso:Title` no), il conteggio a vuoto è `"0"`. Restano `SortBy` ignorato, nessun operatore di intervallo (`PropertyIsBetween` «not supported») e una regressione: `constraint` in KVP ignorato in silenzio, qualunque vincolo → catalogo intero (a luglio `dct:modified` 2025 dava 0). Aperti 1, 6, 7 con numeri invariati.
- **Difetti nella pagina aggiornata**: `keyword_s` e `isOpenData` scritti male (reali `keywords_s`, `isOpendata`; case-sensitive, con i nomi in pagina → 0); `modified` filtra su `sys_modified_dt` (indicizzazione: `2025` → 0 contro 10.424 su `apiso_Modified_dt`, `2026-04-25,26` → 19.050) e non sulla data del metadato; `num` max dichiarato 5000 ma 6000 → 200 con 6.000 risultati.
- **Chiarita la contraddizione su `sort=title`** in `known-issues.md`: il nudo ha sempre dato 400 (Fielddata), a funzionare è `title:asc|desc` (ordine per byte). Tabella delle segnalazioni aggiornata al 4 settembre.

## 2026-09-03 (corretto: `get` con UUID senza prefisso)

- **Rilevato e corretto il falso negativo di `get` su UUID nudo**: `get 7832b30d-8e4a-4900-836d-1d4e960c3325` (scheda PAI dissesti Sicilia) rispondeva «Metadato non trovato» perché l'endpoint item risolve solo la forma `prefisso:uuid`. Nuovo `resolve_item_id` (`item.py`): risolve l'UUID via ricerca tenendo l'unico risultato che lo contiene nell'ID; zero risultati → `ItemNotFoundError`, più di uno → nuova `AmbiguousItemIdError` con i candidati. Collegato a `get` (anche `--xml`/`--html`), `resources` e `search --id`; esportato da `openrndt`. Otto test nuovi (166 totali), ruff e mypy `strict` puliti, smoke test live su scheda PAI. Changelog in `[Unreleased]`, skill Fase 3 aggiornata.

## 2026-08-31 (skill 3.4.1: description dentro il limite di spec)

- **`description` della skill portata da 1253 a 937 caratteri**. La spec Agent Skills fissa il massimo a 1024 (`specs/agent-skills/specification.md`): Claude Code la caricava lo stesso, ma è una tolleranza del runtime e un troncamento a 1024 avrebbe tagliato proprio la coda, cioè l'elenco dei casi in cui la skill **non** va usata - la parte che evita i falsi trigger. Segnalato da un runtime terzo in fase di caricamento. Tagliate solo ridondanze: gli esempi di enti tra parentesi, i servizi WMS/WFS «regionali e nazionali» già coperti dalla frase precedente, «mappe da dati già disponibili». Trigger positivi ed esclusioni restano tutti.

## 2026-08-31 (rilasciata la 3.3.0 su PyPI)

- **[PR #18](https://github.com/ondata/openrndt/pull/18) mergiata in rebase**, tag `v3.3.0`, GitHub Release, pubblicazione su PyPI. Smoke test sulla CLI reinstallata **da PyPI** (`uv tool install openrndt==3.3.0 --reinstall --no-cache`): `get` normalizzato con `contact.email` e tre risorse, `--raw` che torna le sette chiavi della busta, `compact` con `email` e `download`, `--raw --xml` che esce 2, e gli helper importabili da un ambiente creato con `uvx --from openrndt==3.3.0`.
- **La CI ha bocciato il primo push della PR, e aveva ragione**: il test nuovo cercava la stringa `--raw` in `result.output`, ma con il colore attivo Rich intercala codici ANSI dentro il nome dell'opzione e manda a capo dentro il riquadro. In locale passava perché il colore era spento: il test verificava l'ambiente, non il comportamento. Ora il testo si normalizza prima del confronto (via ANSI e bordi, spazi collassati), provato a 40, 60, 80 e 120 colonne.

## 2026-08-31 (correzioni post-valutazione; skill 3.4.0)

- **Chiusi i rilievi della valutazione**. Parità CLI/libreria: `item_record`, `contact_point`, `download_urls`, `bbox_from_envelope` esportati da `openrndt`. `--raw` con `--xml`/`--html` ora è un `BadParameter` invece di un'opzione ignorata in silenzio. README aggiornato in tre punti (documento normalizzato con la dichiarazione di additività, `email`/`download` in `compact`, `item_record` nella sezione libreria), che era l'unica documentazione rimasta alla 3.2.0.
- **Set di ruff dichiarato**: `select = ["E", "W", "F", "I"]`, `ignore = ["E402", "E501"]`. Il default (`E4`, `E7`, `E9`, `F`) non vedeva né lo spazio in coda in `search.py` né gli import fuori ordine, quindi «ruff pulito» diceva meno di quanto sembrasse. Fermato lì e non su `B`/`UP`: quelle regole colpiscono solo codice preesistente e non toccato (`B008` è l'idioma obbligato di Typer, `B904` sono i `raise typer.Exit` dei gestori).
- **Skill alla 3.4.0**: `compatibility` da `>= 3.1.0` a `>= 3.3.0` (insegnava `--raw`, che su una 3.1.0 non esiste), e le sette ricette che ricostruivano a mano da `_source` quello che ora è al primo livello. Le due riscritte sono state riprovate contro l'API viva su `ispra_rm:01IdroHazard_DT`.
- Suite a 158 test (due nuovi), ruff e mypy `strict` puliti.

## 2026-08-31 (valutazione della CLI 3.3.0 e allineamento della skill)

- **Valutazione in `docs/evaluation-cli-v3.3.0.md`** (nome distinto perché `docs/evaluation-v3.3.0.md` è la eval di triggering della skill, numerazione diversa). Verifiche contro l'API viva: il contratto documentato di `get` coincide chiave per chiave con l'output reale; il permalink costruito da `item_record` è identico a quello estratto da `record_url`; su 300 record nessuno perde risorse per l'asimmetria `resources_nst` (`get`) contro `links` (`compact`), e i campi array (`apiso_Lineage_txt`, 263/300) hanno sempre un solo elemento, quindi `_first_str` non scarta nulla di misurabile.
- **Verificata l'additività invece di dedurla**: `get --raw` contro `get` sullo stesso record, le sette chiavi della busta escono identiche e le sedici nuove si aggiungono senza collidere. La 3.3.0 è quindi numerata bene (minor, sotto *Added*); il difetto è solo nella voce di changelog, che dice «invece della busta» e non dice che nessuna chiave preesistente cambia.
- **Rilievo principale**: nessuno dei quattro helper nuovi (`item_record`, `contact_point`, `download_urls`, `bbox_from_envelope`) è esportato in `__init__.py`, contro la convenzione tenuta in 3.0.0 e 3.1.0, e il README non cita né `--raw` né il documento normalizzato: la documentazione per agenti è aggiornata, quella per umani no.
- **Altri rilievi**: il permalink è hardcoded e ignora `OPENRNDT_BASE_URL`; `--raw` con `--xml` viene ignorato in silenzio mentre `--xml --html` dà errore; `ruff check` passa perché la configurazione resta al set di default (`E4,E7,E9,F`) e non vede il `W291` in `search.py:449`.
- **Skill `rndt-explorer`**: allineata dove il commit l'ha toccata (`compact` con `email`/`download`, `result-structure.md` con il documento normalizzato e `--raw`), ferma alla 3.2.0 nelle altre reference: `compatibility` dichiara ancora `>= 3.1.0` mentre insegna `--raw`, `SKILL.md:204` chiama il default «JSON Elasticsearch», la Fase 4 e `output-formats.md` mandano ancora a `_source.links_s`, la lista dei campi di `compact` in `output-formats.md` non ha `email`/`download`, e `workflows.md:207` ricostruisce a mano i tre campi che ora sono al primo livello.

## 2026-08-31 (v3.3.0 - output CLI: get normalizzato, compact email+download)

- **`get` normalizzato** (verificato su API reale): parte dal confronto col mirror CKAN di dati.gov.it, dove email/licenza/bbox sono solo proiezioni del RNDT grezzo. `_source` li ha già ma l'output JSON sputava la busta ES. Ora `--format json` (default) costruisce il documento: id/title/org/type/category, date updated (scheda) e indexed, `data_date` (del dato), `contact` (name/email/website da `PuntoDiContatto*`), `bbox` (da `envelope_geo`), `lineage`, `resources` (come `resources --no-check`) e `url` permalink; `_source` preservato. `get --raw` ripristina la busta. 3.3.0 chiude il gap: `result-structure.md` documentava già il normalizzato che la CLI non emetteva.
- **`resources` ora legge `resources_nst`**: risorse tipizzate dal catalogo (`url_s`+`url_type_s`) con precedenza su links/links_s/webServices_s, dedup per URL (verificato: source WMS/WFS diventa `resources_nst`).
- **compact + `email` e `download`**: scremata a basso costo con "chi contatto / come scarico". Fields da `PuntoDiContattoEmail_s` (500/500 su campione) e `url_download_s`+`url_http_download_s` (488/500), tipi misti normalizzati.
- Nota: il `jq` sul PATH della shell di sessione è un builtin che si autodichiara jaq 2.3.0; jq vero = `/home/aborruso/bin/jq` (jqlang 1.7.1).

## 2026-08-31 (eval di triggering della descrizione)

- Costruita con l'utente una eval di trigger: 21 query approvate una a una (10 positive, 11 negative costruite sui quasi-raggiungimenti delle skill concorrenti) più 6 di holdout, 3 run per query, giudice = modello di sessione con la lista reale delle concorrenti. Baseline: recall 10/10 ma 2 falsi positivi (geoportale regionale da sfogliare, Corine Land Cover europeo). Applicata la V2 (scope catalogo nazionale dei metadati + non-goal espliciti): 21/21 sul set, 6/6 su holdout, riprova post-applicazione 4/4. Dataset in `skills/rndt-explorer/evals/trigger-evals.json`, misure in `skills/rndt-explorer/evals/trigger-results.json`, dettagli in `docs/evaluation-v3.3.0.md`.

## 2026-08-30 (skill sfoltita: SKILL.md da 464 a 371 righe)

- Spostati nelle reference i blocchi che erano cresciuti nel corpo: conteggio difendibile e nota completa su `isOpendata` in `workflows.md` §11, ricetta «ente che non pubblica in proprio» in §12, operatori e tabella wildcard in `search-syntax.md`, campi del check di `resources` in `result-structure.md`. In `SKILL.md` restano la regola operativa e il rimando. Il filo delle cinque fasi torna leggibile senza perdere nulla: le reference passano da 1465 a 1623 righe.


## 2026-08-30 (iteration-2 della valutazione skill, e quattro correzioni)

- **Iteration-2**: 5 casi, skill attuale contro lo snapshot di stamattina (`0441063`), grading indipendente per caso. Pass rate identico (96,6%), ma i punti si spostano: la nuova vince su Padova (6/6 contro 5/6: aggrega per ente, distingue `apiso_OrganizationName_txt` da `EnteResponsabile_s`, cita 40 id verificabili, mentre la vecchia ne cita uno solo), perde sul conteggio idrografia (5/6 contro 6/6: costruisce un universo più largo senza misurarne il rumore, e il 231 pubblicato contiene ortofoto e immagini satellitari). Su scheda catastale, WMS e footprints pareggio, con la nuova migliore nel merito (data confermata dall'XML, scelta consapevole fra duplicati, copertura 82 contro 71 record).
- **Errore non intercettato da nessuna assertion**: nell'eval 3 la versione nuova ha scartato il layer 1:100.000 citando un limite di scala che è del layer 2 (236.235 contro 944.940, verificato oggi sul GetCapabilities), consegnando il 1:500.000. Da qui la correzione sui limiti di scala.
- **Quattro correzioni alla skill**: chiavi di `resources` (`type`/`url`, non `dctype`/`href` come in `links[]`); controllo del rumore dentro il perimetro prima di pubblicare un conteggio, con le tre ricette `jq`; limiti di scala da leggere sul layer che si intende usare più il conteggio dei colori della tile (verificato: layer 1 dà 54 colori su Roma e 1 su tutta l'Italia); e riformulazione delle tre consegne GeoLibre, dove `export_html` non è "una pagina chiusa per chi deve solo guardare" ma l'applicazione dentro una pagina, che permette a chi riceve di aggiungere layer, confrontare e interrogare - l'interfaccia di editing è il prezzo di questo, non un difetto.


## 2026-08-30 (skill: terza consegna, l'URL di GeoLibre Web)

- **GeoLibre Desktop e CORS, misurato** con un progetto di cinque layer: i GeoJSON da URL (`add_vector_layer`) si vedono anche senza header CORS (FVG), le tile WMS no (FVG, e ISPRA ArcGIS col doppio header); con header singolo tutto si vede. La desktop legge i vettoriali per via nativa e le tile in webview. Tabella in `geolibre.md`. Nel campione di 3000 record nessun link punta direttamente a un `.geojson`: il GeoJSON da condividere lo si produce da un WFS o da `footprints`.
- **Ridimensionata dopo la sonda sul catalogo**: su 3000 record `dataset`, 163 endpoint WFS per 2041 link; 98 vivi, 70 con GeoJSON, 48 con CORS: 236 link (11,6%), quasi tutti Sardegna e Bolzano; l'Agenzia delle Entrate (1437 link) non emette GeoJSON. La consegna 3 è ora «URL a un file che pubblichi tu» (progetto o footprints su gist/Pages); l'URL diretto a un WFS di un ente resta come nota con i numeri. Chiarito che il vincolo CORS vale per tutte e tre le consegne, HTML compreso: la pagina non contiene i dati e da `file://` l'origine è `null`.
- **`geolibre.md`, sezione «Condividere con un URL»**: `web.geolibre.app/?data=<dato>` e `?url=<progetto>`, provati su casi RNDT. Si apre: la `GetFeature` GeoJSON di Regione Sardegna (un solo `Access-Control-Allow-Origin: *`), un `footprints.geojson` su gist, un `.geolibre.json` su gist con `?url=`. Non si apre: FVG (GeoJSON ma niente CORS), Agenzia delle Entrate (niente GeoJSON). Regole: percent-encoding del valore di `data`, niente parametro di vista quindi via le bbox nazionali/mondiali prima di pubblicare, pre-check `curl -H Origin` con una sola riga CORS, raw di gist pinnato al commit.

## 2026-08-30 (skill: due consegne per GeoLibre)

- **`geolibre.md` e Fase 5**: regola delle due consegne. Il file progetto `.geolibre.json` è la fonte (JSON leggibile, modificabile, con `metadata` RNDT) e va a chi ha GeoLibre Desktop; la pagina di `export_html` è chiusa e va a chi deve solo guardare. Il progetto si conserva sempre. Motivo: [opengeos/GeoLibre#2163](https://github.com/opengeos/GeoLibre/pull/2163) (mergiata oggi) registra `.geolibre` come tipo di file di sistema, e da lì il progetto diventa apribile con un doppio clic. Finché `geolibre-mcp` vuole un path `.json`, si salva `.geolibre.json`, compatibile anche dopo. Dichiarato che il progetto non aggira CORS/`http`: la desktop è la stessa MapLibre in webview.


## 2026-08-30 (valutazione della skill rndt-explorer con test reali; CLI 3.2.0)

- **Cinque casi di test** (ente che non pubblica, lettura scheda con licenza e date, conteggio open data "difendibile", WMS su mappa condivisibile, footprints per QGIS) eseguiti da subagenti con e senza skill, più un check statico di tutti i comandi della skill contro l'API viva. Risultati in `skills/rndt-explorer-workspace/iteration-1/`. Pass rate identico (97%) perché le assertion erano poco discriminanti; la differenza è di merito: con skill la data usata è quella del dato e non della scheda, il permalink è quello canonico, la scheda scelta è la più recente. Nel caso "ente che non pubblica" la baseline è stata più completa (AVEPA, comuni della cintura): aggiunto un passo di completezza alla ricetta.
- **Tre difetti della CLI corretti (3.2.0)**: `discover` diceva «AND implicito» e «leading wildcard non supportato su campo», entrambi falsi (lo spazio è OR: `catasto siciliana` 8.903 = `catasto OR siciliana`, con AND 1); `sort_values` dava `relevance` per verificato; `resources` dichiarava morto `sgi2.isprambiente.it` (solo TLS 1.2 `AES128-SHA`, rifiutato da OpenSSL a SECLEVEL 2) - ora la probe usa `@SECLEVEL=1` e riprova in GET su errore di trasporto.
- **Skill 3.3.0**: nota storica al posto dell'avviso su `192.168.3.34` (bug RNDT risolto); esempio «solo dataset» che dava 0 sostituito; numeri di riferimento al 2026-08-30; `indexed` non è nel csv/table di default; il tipo di data (`revision`/`creation`) si conferma solo dall'XML; duplicati AdE (schede 2021 senza licenza vs 2025 CC BY); `ok=true` di `resources` non prova che un WMS serva mappe (PCN: GetCapabilities 200, GetMap `ServiceException`) con ricetta GetMap; CORS con due `Access-Control-Allow-Origin` (ArcGIS ISPRA) che blocca GeoLibre/MapLibre ma non Leaflet; workflow §10 con ricetta jq fissa per classificare le bbox (locale/regionale/nazionale/mondo), verificata: 82 record, 1 siciliano.


## 2026-08-29 (guida GeoLibre nella skill: dai risultati di ricerca alla mappa)

- **`references/geolibre.md` diventa una guida operativa** (274 righe): i tre esiti che ha senso mettere su mappa - dove stanno i dataset trovati (`footprints`), il dato via servizio (WMS), il dato vero (WFS o file) - ciascuno con la sequenza di comandi, più una sezione su altri usi sensati, la tabella sintomo/causa/verifica e il pre-check GDAL come regola trasversale.
- **Verificati due percorsi nuovi.** `footprints` → `add_geojson_layer` → `classify_layer`: la classificazione vuole una colonna numerica, mentre `resources` è un array e `open` un booleano, quindi serve un passaggio `jq` che derivi `n_risorse`; su 40 record "uso del suolo" solo 8 avevano risorse collegate. E il join `footprints` + `openrndt resources` per colorare le bbox in base a quanti endpoint rispondono: su 8 record, 7 senza alcuna risorsa e l'ottavo con una viva su due.
- **WFS: `srsName=EPSG:4326` non è opzionale.** Senza, un GeoServer regionale ha risposto in EPSG:7791 (`[555955, 4377948]` invece di `[9.65, 39.55]`): in una mappa web il dato finisce fuori dal mondo. La `GetFeature` con `outputFormat=application/json` è per il resto un URL GeoJSON che `add_vector_layer` prende così com'è.
- **Dichiarato cosa non è verificato**: WMTS, WCS, GeoTIFF/COG ed Esri MapServer/ImageServer. Su questi ultimi il campione è concentrato su pochi host e quelli provati non rispondevano (host che non risolve, timeout).

## 2026-08-29 (ponte verso GeoLibre: reference nella skill, due issue e una PR upstream)

- **Nuova reference `skills/rndt-explorer/references/geolibre.md`** e Fase 5 in SKILL.md: come portare un record RNDT su una mappa [GeoLibre](https://geolibre.app) con la skill e il server MCP di quel progetto. Sei regole ricavate provando su record veri, non dedotte: il nome del layer WMS non sta nel metadato (si ricava dal GetCapabilities o dal link GeoNode); gli endpoint catalogati in `http` vanno promossi a `https` o la webview blocca le tile; la risorsa va provata prima con `gdalinfo`/`ogrinfo`, che gira sullo stesso GDAL che usa GeoLibre e intercetta https, CORS e supporto alle `Range`; i layer WMS vanno scritti con `source.bounds` o lo «zoom to fit» non fa nulla; lo swipe fra due WMS richiede due id per lato; un file locale va inlineato, perché il lettore vive nel filesystem virtuale della pagina e non vede il disco.
- **Misurata la disponibilità di risorse sul catalogo** (3000 record): WMS 2131, WFS 1938, shapefile zippato 917, Esri MapServer 159, GeoTIFF 30, WMTS 18, WCS 15, ImageServer 13, GeoPackage 12.
- **Skill alla 3.2.0 e `skills-lock.json` non più tracciato**: `metadata.version` è la versione della skill e non della CLI, la versione minima di CLI si dichiara in `compatibility` (`>= 3.1.0`); la convenzione è in `knowledge/skill.md`. Il lockfile lo scrive `npx skills` e registra l'installazione locale della skill, path assoluto della macchina compreso: non descrive il progetto, è passato in `.gitignore`. Il suo `computedHash` era fermo al commit iniziale della v0.1.0.
- **Tre segnalazioni a GeoLibre**: [issue #2153](https://github.com/opengeos/GeoLibre/issues/2153) (shapefile zippato da URL: funziona nell'app desktop, fallisce sul web con un errore GDAL che non dice la causa), [issue #2154](https://github.com/opengeos/GeoLibre/issues/2154) (drag & drop di un file progetto per cambiare progetto invece di aggiungere un layer), [PR #2155](https://github.com/opengeos/GeoLibre/pull/2155) (`add_swipe` scriveva solo l'id del layer di progetto: per i tipi raster il controllo agisce su `layer-<id>-raster`, quindi il layer restava senza lato e veniva disegnato su entrambe le metà; tre test aggiunti, suite di 325 test verde).

## 2026-08-29 (release 3.1.0)

- **Rilasciata la 3.1.0**: bbox validata lato client, campi `open`/`license`/`url` negli output sintetici, codelist `AmbitoTerritoriale_s` corretta, skill `rndt-explorer` riverificata comando per comando. PR #16, mergiata in rebase.

## 2026-08-29 (bbox validata, licenza e permalink negli output, skill riverificata)

- **`--bbox` è validata prima della chiamata**: quattro valori numerici, longitudini in -180..180, latitudini in -90..90, `xmin < xmax`, `ymin < ymax`; `ValueError` che la CLI traduce in exit 2. Chiude un falso successo verificato: `--bbox "non,valido"` e `--bbox "12,45,11"` restituivano 23.738 record con exit 0, cioè il catalogo intero a chi aveva chiesto una provincia, perché l'API ignora in silenzio una bbox malformata. Era la raccomandazione 2 di `docs/evaluation-v3.0.0.md` del 9 agosto, rimasta aperta.
- **Nuovi campi `open`, `license` e `url`** in `compact`, nei tre profili `csv`/`table` e nelle proprietà di `footprints`. `open`/`license` vengono da `isOpendata` e sono riportati come sono, senza normalizzare: misurato su 3000 record, il campo è presente sul 72% (55% escludendo l'Agenzia delle Entrate, 1177 record da sola) e in un terzo dei casi contiene il solo marcatore `opendata`. `url` è il permalink `rel=alternate text/html` della scheda, presente su 200 record su 200 nel campione. Nuovi export `record_license` e `record_url`; `__all__` passa da 10 a 12 voci.
- **Resa a terminale distinta**: in `--format table` `url` non si stampa, `open` esce sì/no e `license` è troncata a 60 caratteri, perché il campo del RNDT contiene spesso paragrafi interi. In `csv`, `compact` e `footprints` i valori restano interi. L'header CSV cambia: è una modifica additiva, da rilasciare come 3.1.0.
- **Skill `rndt-explorer` riverificata comando per comando** (90 comandi estratti da SKILL.md e dalle 7 reference ed eseguiti live). Tre correzioni: la tabella dei wildcard dava il leading wildcard per bloccato sui campi con nome esplicito e non lo è (`EnteResponsabile_s:*Siciliana` → 62, come la frase esatta, mentre senza asterisco → 0; quando una wildcard su `_s` dà 0 la causa è la case-sensitivity); la ricerca per ente ospite di un ente sovraordinato ha ora una sequenza misurata (nomi suggeriti dalla CLI, poi frase esatta del territorio con 13 record tutti pertinenti, poi territorio più bbox o ente sovraordinato) al posto di `--bbox` + `AmbitoTerritoriale_s:Locale`, che copre 41 record su 3000 e lascia passare i record a estensione nazionale; nota sulla copertura reale di `isOpendata`. Sanata anche la contraddizione fra SKILL.md e `search-syntax.md` su `contact_organizations_s`.
- **`codelists.py`**: `AmbitoTerritoriale_s` era documentato come `Nazionale | Regionale | Provinciale | Comunale`. `Provinciale` e `Comunale` non esistono in catalogo: i valori reali sono `Regionale` 1811, `Nazionale` 156, `Locale` 41 su 3000, più `Regional`/`Local` in inglese, e il campo manca sul 28%. Era `discover --what lucene_fields` a dire il falso.
- **Riverificate le sette segnalazioni inviate ad AgID** (18 luglio e 10 agosto): risolta solo la quarta, i link `rel=alternate` non contengono più l'IP privato `192.168.3.34` né nell'API né nel GetCapabilities CSW. Restano aperte «Considera valori vuoti», il sort per data di pubblicazione, gli esempi della guida CSW (ma `[object Object]` è diventato un intero valido), `dataCategory` che non filtra, la licenza non selezionabile e la ricerca per ente. Dettaglio in chat, non ancora in un documento.
- 146 test verdi (5 nuovi sulla bbox, 6 su licenza e permalink), ruff e mypy puliti. Aggiornati README, `knowledge/` (output-formats, error-handling, cli/search, cli/footprints, library/python-api) e la skill.

## 2026-08-29 (skill /new-command, valutazione per l'adozione)

- **Valutazione 3.0.0 dal punto di vista di tecnici GIS, giornalisti e ricercatori** in `docs/evaluation-v3.0.0-adozione.md`: benestare al lancio pubblico. Flusso completo verificato oggi, dal record `arpa_ve:Stato_Chimico_Fiumi_DGR_3_2022` al GeoPackage del layer descritto (867 punti) in circa 3,3 secondi, con in mezzo un passaggio manuale: gli URL che `resources` restituisce sono `GetCapabilities` dell'intero GeoServer, e il nome del layer va ricavato a mano dal link GeoNode del metadato; esempio 6 del README rifatto, 107 endpoint WMS in 11 secondi (il README ne dichiara 108). Difetti lato CLI in ordine di gravità: bbox non validata (`--bbox "non,valido"` e `--bbox "12,45,11"` restituiscono il catalogo intero con exit 0, raccomandazione già scritta il 9 agosto e non implementata), licenza e permalink della scheda assenti da `compact`/`csv`/`table`/`footprints`, chiavi diverse per la stessa cosa fra `search` (`href`/`dctype`) e `resources` (`url`/`type`).
- Aggiunta in locale (non versionata, `.claude/` è gitignored) la skill `/new-command`: procedura per aggiungere un comando alla CLI coprendo i sette punti che deve toccare (modulo di dominio, `cli.py`, `__all__`, test mockati, `knowledge/cli/` + `cli/index.md` + `library/python-api.md`, README, skill `rndt-explorer`). Nasce dal fatto che nessun controllo esistente vede un comando arrivato a metà: ruff, mypy e la suite passano lo stesso, e `docs-drift.sh` è a grana di directory.
- Trovate due derive di documentazione, non ancora corrette: `knowledge/conventions/output-formats.md` elenca i campi di `compact` senza `indexed` (che `cli.py` emette dalla 3.0.0, e il README documenta); `knowledge/library/python-api.md` dichiara un `__all__` di 7 voci mentre ne ha 10 (mancano `compact_results`, `record_dates`, `organization_names`).

## 2026-08-09 (v3.0.0: date separate, ricerca per ente, fix latency)

- **`updated` e `indexed` non sono più lo stesso campo**. In `table`/`csv`/`compact`/`footprints`, `updated` è ora `apiso_Modified_dt` (data della scheda, quella su cui filtrano `--updated-from/--updated-to`) e `indexed` è `sys_modified_dt` (indicizzazione nel catalogo, il campo top-level `updated` dell'API). Era una collisione di nome interna alla CLI: si filtrava su un campo e se ne leggeva un altro, e dopo `--sort apiso_Modified_dt:desc` la colonna mostrata era scorrelata dall'ordine. Verificato live: record catasto con `updated 2026-04-25T15:37:34Z` e `apiso_Modified_dt 2019-11-13`. Rottura del formato → **3.0.0**.
- Dove non si può rinominare (`--format json`, passthrough del payload API) la CLI stampa una nota su stderr, ma solo quando la ricerca usa un filtro o un ordinamento sulle date; la tabella porta la legenda in calce.
- **`--org` / `--org-exact` su `search` e `footprints`**. `--org` cerca la frase su `apiso_OrganizationName_txt` (campo analizzato: case-insensitive, ordine dei token irrilevante). Verificato live: `--org "comune di torino"` → 269 record, tutti e soli del Comune di Torino. `--org-exact` resta per il confronto esatto su `EnteResponsabile_s`.
- **Su zero risultati con `--org` la CLI mostra i nomi reali in catalogo**: una sola query esplorativa sul token più distintivo, aggregata a valle (l'API ignora `facet`, verificato). `--org "comune di bologna"` → `Citta' metropolitana di Bologna | Regione Emilia-Romagna`: il Comune di Bologna non pubblica in proprio.
- **Fix `latency_ms` sempre 0** in `resources --check`: la durata era misurata in secondi ed emessa come millisecondi. ISPRA WMS/WFS/download passano da `0/0/0` a `147/139/129` ms. Il test esistente passava anche col bug (`isinstance(int)` e `>= 0`): ora la durata è iniettata e il valore atteso è esatto.
- **Corretto un suggerimento sbagliato introdotto ieri**: su zero risultati la CLI consigliava per gli enti `contact_organizations_s:*nome*` definendolo «esatto e case-sensitive». Live: `*bologna*` → 0, `*Bologna*` → 112 ma quasi tutti di Regione E-R e ARPAE che *nominano* Bologna. Ora rimanda a `--org`.
- Tabella profilo `default`: aggiunta la colonna `org`. `author` contiene la sorgente di harvest (`csw.piemonte`), non l'ente.
- Verificata e smentita la debolezza «colonne troncate» del report: Rich usa `overflow="fold"`, manda a capo senza perdere caratteri.
- API di libreria: `record_dates()` e `organization_names()` esportate al top-level insieme a `compact_results()`.
- Test 123/123 verdi, ruff e mypy puliti. README, skill (`SKILL.md`, `search-syntax.md`, `result-structure.md`, `output-formats.md`, `workflows.md`) e bundle `knowledge/` allineati.

## 2026-08-09 (CLI: resources con redirect, latenza e batch)

- **`resources` segue i redirect (max 3) solo verso host pubblici**: validazione per hop con la stessa allowlist dell'URL iniziale. L'endpoint ARPA Veneto (`http://gaia.arpa.veneto.it/…`, 301→https) prima dava `ok=false` — un falso negativo su un servizio funzionante — ora `ok=true, redirected=true`. Un 3xx verso host non pubblico (es. link-local) non viene seguito: `error=redirect-blocked:…`. Mantenuta e rafforzata la postura fail-closed (niente follow cieco).
- **`latency_ms` per endpoint**: durata complessiva della probe; distingue un 200 veloce da uno lento. Verificato live: WMS/WFS ARPA Veneto 1ms dopo il redirect.
- **Batch**: `resources <id1> <id2> …` → `{"count": N, "results": [per-id]}`; errori per-record raccolti (metadato inesistente, HTTP, rete) senza fermare il batch. Formato a ID singolo invariato (retro-compatibile). Verificato live su 2 metadati (ARPA Veneto + ISPRA).
- Campi riga: `redirected`, `redirect_count`, `redirect_url` (prima destinazione) aggiunti all'output del check.
- Test: +6 (redirect bloccato vs seguito, too-many-redirects, latency, batch 2 id, batch con errore) e aggiornato il test «non segue redirect» → «blocca redirect verso host non pubblico». 106/106 verdi, ruff e mypy puliti.
- Skill aggiornata (Fase 4: batch, redirect, latency, campi del check) e `references/result-structure.md` con la tabella dei campi del check.

## 2026-08-09 (CLI: zero risultati e sort parlanti)

- **`search`/`footprints` con 0 risultati ora spiegano perché**: su stderr arrivano suggerimenti contestuali — wildcard su `--q` (solo per testo libero; per `campo:valore` ricorda che il valore è esatto e i campi `_s` sono case-sensitive), rimozione di `--data-category`/`--time`/`--bbox` uno alla volta, e per gli enti il nominativo esatto in `contact_organizations_s` oppure la ricerca per territorio (`--bbox` + `AmbitoTerritoriale_s:Locale`). Incentrato sul caso reale verificato: `apiso_OrganizationName_txt:"Comune di Bologna"` → 0.
- **Errore HTTP con `--sort` attivo → promemoria dei campi ordinabili** (`title`, `apiso_Modified_dt`; `dateAscending`/`dateDescending`/`relevance` ignorati; rimando a `discover --what sort_values`). Verificato live: `--sort title` (senza direzione) → 500 con contesto leggibile.
- Test: +2 (hint su stderr in json con `total` a oggetto, sort-500 con campi ordinabili), estesi i due zero-results esistenti (csv, compact) con l'assert sui suggerimenti. 101/101 verdi.
- Skill `rndt-explorer` aggiornata: sezione «Zero risultati? Leggi i suggerimenti» in Fase 2 (cause ricorrenti: periodo vuoto, ente non indicizzato, bbox nazionale), nota sort-500, e sezione dedicata in `references/search-syntax.md`.

## 2026-08-09 (rework esempi README)

- **README riscritto con esempi verificati live** (sezione "Esempi verificati", 11 scenari): ogni comando eseguito contro il catalogo reale il 2026-08-09, URL controllati con HTTP, output citati verbatim. Stato aggiornato a v2.0.
- **Audit degli esempi precedenti**: 2 URL su 8 morti — WMS ortofoto Provincia di Lodi (`sdi.provincia.lodi.it`, DNS ok ma TCP down a 2 tentativi) e WFS Regione Basilicata (`rsdi.regione.basilicata.it`, idem) → sostituiti con endpoint verificati 200 (Lombardia Ortofoto 2024, Sardegna, Piemonte mapproxy; WFS ARPA Veneto + ISPRA).
- **Numeri magici invecchiati**: Lombardia 430→438, edificato Bologna 40→44, frane open data 259→268 (catalogo cresce) → nel nuovo README i totali sono quelli del giorno di verifica, con nota esplicita.
- **Nuovi esempi wow verificati**: record → WFS → `ogr2ogr` GPKG in 2.2s (ARPA Veneto, 585 KB); sweep 108 WMS unici tema Idrografia in 10s; comune → 4 dataset CMBO con email contatto; footprint GeoJSON QGIS-ready.
- Nota onesta documentata: l'endpoint ARPA Veneto è catalogato in `http` e risponde con redirect a `https` (per questo `resources` senza `--no-check` dà 301, non 200 — `ogr2ogr` lo segue da solo).

## 2026-08-09 (valutazione utilità per figure professionali)

- **Valutazione v2.0.0 con verifica live contro l'API reale** in `docs/evaluation-v2.0.0.md`, scenari per tecnico GIS, analista spaziale e ufficio comunale. Esito: ottimo per GIS e analista, buono con attrito per il comune.
- Punto debole principale confermato dal vivo: **la ricerca per ente**. `apiso_OrganizationName_txt:"Comune di Bologna"` → 0 (testo analizzato), `EnteResponsabile_s` e prefisso IPA `c_a944` → 0 (comune non indicizzato con quei nomi), wildcard su `contact_organizations_s` → over-match. Percorso robusto per il comune: `AmbitoTerritoriale_s:Locale` + `--bbox` (15 record per l'area di Bologna vs 2789 con solo bbox).
- Verifiche live di conferma: filtro `--time` combinato (42 = atteso), `resources` con status 200 e probe HEAD, CSV `--profile qgis` pronto per QGIS, `footprints` GeoJSON valido, XML ISO 19139 valido, 5000 record `compact` in 36s, sort invalido → HTTP 500 con messaggio minimo (non traceback). 99/99 test verdi.
- Nuove proposte in `docs/future-ideas.md`: flag `--org`/`--suggest-org`, zero-risultati e sort invalido parlanti, `resources` in batch con latenza, tabella `--wide`.

## 2026-08-09 (release 2.0.0)

- **`--profile` era una trappola silenziosa**: `openrndt search --profile gis` stampava JSON, perché il preset di colonne vale solo per `table`/`csv` e `--format` è globale (va prima del sottocomando). Nessun errore, nessun avviso: l'opzione veniva semplicemente ignorata. Ora `--profile` senza `--format` esplicito attiva da solo `table`, e con `--format json|compact` espliciti la CLI dice su stderr che il preset non si applica.
- Il meccanismo è `output.set_mode(mode, explicit=...)`: il default `json` è marcato non-esplicito, così i comandi possono sovrascriverlo senza sovrascrivere una scelta dell'utente. Stessa distinzione su `--profile`, che passa a default `None` per separare «non passato» da `--profile default`.

## 2026-08-09 (release 1.1.0)

- **Rilasciata la 1.1.0**: comandi `resources` e `footprints`, profili `--profile gis|qgis`, filtri temporali `--updated-*`/`--published-*`, alias CRS per la bbox, flag `--version`. PR #12 e #13.
- **`resources` dichiarava rotti endpoint funzionanti**, sul suo stesso esempio di documentazione: il fallback a `GET` era limitato a `405/501`, ma i WMS/WFS reali rifiutano `HEAD` con 403/500 pur rispondendo 200 a `GET` (verificato su `age:D_E973_MARSAGLIA`, entrambe le risorse davano `ok=false`). Ora qualunque `4xx/5xx` viene riverificato in streaming senza scaricare il body. Difetto trovato da noi, non dai reviewer.
- **La versione aveva tre punti allineati a mano e uno era già disallineato**: pacchetto a 1.0.0, `USER_AGENT` fermo a `openrndt/0.1` dalla release precedente. Ora `_version.py` legge i metadati della distribuzione: `pyproject.toml` è l'unico punto da alzare, e `tests/test_version.py` impedisce il ritorno della deriva.
- **Hardening del check risorse** dopo sei giri di review automatica: allowlist di schema, blocco degli indirizzi non pubblicamente instradabili (incluso il CGNAT `100.64.0.0/10`, che sfuggiva a `is_private`/`is_reserved`), fail-closed quando il DNS non risolve, redirect non seguiti. **Declinato il pinning DNS**: chiude una finestra TOCTOU reale ma romperebbe il routing per nome sugli endpoint che lo strumento esiste per verificare — il reviewer ha ritirato il rilievo.
- **Un test faceva risoluzione DNS reale** (`test_cli_resources_json_with_check` verso `*.agenziaentrate.gov.it`), contro la regola «nessuna chiamata di rete nei test». Ora `conftest.py` stubba `getaddrinfo` per tutta la suite.
- Aggiunti in locale (non versionati, `.claude/` è gitignored): hook di lint+mypy sugli edit, hook che avvisa quando `src/` cambia senza `knowledge/` e `LOG.md`, skill `/release`, subagent `rndt-api-verifier`.

## 2026-07-27 (verifica post-email RNDT)

- **Riverificati live i 6 punti dell'email a info@rndt.gov.it (18/07): nessuno risolto.** (1) checkbox «Considera valori vuoti»: stesso JS inline (AND dei 3 range 1900–2100), ancora spuntata di default; (2) `sort=apiso_PublicationDate_dt:desc|asc` ancora ignorato (`apiso_Modified_dt` ok); (3) CSW: esempio §2.2.1 → 0 record e `numberOfRecordsMatched="[object Object]"`, GetDomain ancora `false`; (4) link `alternate` ancora su `192.168.3.34:8080` (anche OpenSearch nel GetCapabilities); (5) `dataCategory` ancora no-op (23.650 = totale); (6) nessun campo licenza normalizzato, conteggi CC invariati a meno dei nuovi record.
- Catalogo cresciuto da 23.632 a 23.650 record.

- **Ispezione del frontend ufficiale** (Ricerca Dettagliata) con `agent-browser` (cattura network/HAR headed). Riscritti `tmp/bugs-incoerenze.md` e `tmp/proposte-rndt.md` con le prove di oggi.
- **Correzione importante**: `apiso_PublicationDate_dt` **esiste** (8.402/23.632 record) ed è **filtrabile** via `q=…:[range]`, ma **non ordinabile**. Contraddice la nota precedente ("campo inesistente"): corretti `knowledge/api/known-issues.md` e issue #4. Il *filtro* per data di pubblicazione del metadato si può; l'*ordinamento* no.
- **Solo `title` e `apiso_Modified_dt` sono ordinabili** (confermato indipendentemente dal menu "ORDINA PER" del portale, che offre solo quei due). Ignorati `orderBy=`, `searchText=`, `after/before` (parametri nativi Esri che il frontend costruisce ma l'endpoint pubblico non onora).
- **Bug nuovo → issue #9**: la Ricerca Dettagliata mette in AND tutti e 3 i campi data quando ne filtri uno solo; "Considera valori vuoti" non funziona (campo assente non matcha `[1900 TO 2100]`). "incendi creati dal 2024 a oggi" → portale 0, reali 15.
- **Campo licenza incoerente**: `isOpendata` a volte `null` con la licenza solo in `apiso_OtherConstraints_s` (tutti i dataset AIB del MASE) → `isOpendata:*` perde open data reali. Aggiunto a issue #8.
- Riconfermati live #2 (IP interno 192.168.3.34, anche nei link export della UI ufficiale), #5 (CSW SortBy ignorato).
- Contatti supporto RNDT trovati: `info@rndt.gov.it`, Skype `rndt.help`.

## 2026-07-17 (skill audit)

- **Audit live della skill `rndt-explorer`** (comandi eseguiti contro l'API reale). Esito: struttura a 4 fasi solida, 4 punti stale corretti:
  - `workflows.md` #3/#4 usavano `--sort dateDescending` (che NON ordina, riconfermato live) → sostituito con `apiso_Modified_dt:desc` + warning.
  - `workflows.md` citava `apiso_PublicationDate_dt` → campo inesistente (verificato su record reale), rimosso; lista campi data corretta.
  - **Scoperta: il sort su `title` ora funziona** (`title:asc` ordina alfabeticamente) — l'API è cambiata rispetto a maggio-giugno, quando dava "Fielddata is disabled". Aggiornati `search-syntax.md`, `codelists.py` (commento), `knowledge/api/known-issues.md`. I campi garantiti sortable restano `_s`/`_dt`/`_i`.
  - `output-formats.md` non menzionava `compact` → aggiunta sezione dedicata (incl. `resources: []` → serve `get`).
  - SKILL.md: frontmatter v0.1→1.0, installazione da PyPI in compatibility, opzioni globali `--timeout`/`--base-url`.
  - **Nuovo workflow 7 per data journalist** (verificato end-to-end live su record ISPRA "Popolazione rischio alluvioni"): compact+isOpendata → `search --id` per link con dctype → `get` per licenza/ente/data (citazione fonte) → `ogr2ogr` dal WFS. Note oneste: enclosure raro, `isOpendata` a volte generico, download spesso dietro portali regionali.
  - Sanity numbers aggiornati al 2026-07-17 (catalogo 23.580→23.632).
  - Aggiunti `apiso_CRS`, `apiso_Format_s`, `isOpendata` ai campi utili di `search-syntax.md` (per operatori GIS).
- 55/55 test, ruff e mypy verdi (unica modifica codice: commento in `codelists.py`).

## 2026-07-17

- **Valutazione readiness produzione v0.1.0** in `docs/evaluation-v0.1.0.md`: codice production-grade, gap tutti infrastrutturali (no CI, no mypy, metadata PyPI incompleti, manca `py.typed` e CHANGELOG). Roadmap verso v1.0 inclusa.
- **Knowledge bundle OKF** in `knowledge/`: documentazione del progetto in Open Knowledge Format (markdown + frontmatter YAML, leggibile da umani e agenti). 18 file: project, architecture, skill, cli/ (search, get, discover), library/, api/ (endpoint + bug noti verificati live), conventions/ (errori, output, testing). Validato conforme OKF v0.1 (frontmatter `type`, cross-link integri).
- **`py.typed`** (PEP 561) aggiunto in `src/openrndt/`: verificato presente nel wheel dopo `uv build` senza bisogno di config aggiuntiva (`uv_build` lo include automaticamente). 38/38 test verdi. Primo punto della roadmap v1.0 in `docs/evaluation-v0.1.0.md`.
- **`mypy --strict` pulito** (secondo punto roadmap): aggiunto al gruppo dev, config `[tool.mypy]` in `pyproject.toml`. 5 fix reali: `discover()` in `cli.py` riusava la variabile `section` con due tipi diversi (rinominata `values`); `dict` senza type-arg in `client.py`; 3 `no-any-return` (`response.json()` non annotato) in `search.py`/`item.py`, risolti annotando la variabile o con `cast`. 38/38 test e ruff ancora verdi.
- **CI GitHub Actions** (terzo punto roadmap): `.github/workflows/ci.yml`, matrice Python 3.12/3.13, step `uv sync --locked` → `ruff check` → `mypy` → `pytest -v` su push/PR verso main. Sequenza verificata localmente prima del commit.
- **Metadata `[project.urls]`** (quarto punto): aggiunti `Repository`/`Issues` verso `github.com/ondata/openrndt`; rinominati i link RNDT (`RNDT Portal`/`RNDT REST API`) per chiarire che non sono il repo del codice.
- **README: installazione da PyPI** (quinto punto): sezione dedicata con `uv tool install openrndt`/`uvx`, nota onesta che il package non è ancora pubblicato; installazione locale riorganizzata in sezioni "Da locale" / "Per sviluppo".
- **`--timeout` configurabile in CLI** (sesto punto): nuova opzione globale, stesso pattern di `--base-url` (override in `config.py`: `get_timeout()`/`set_timeout()`, usato come default da `client.rndt_request()`). Verificato live: `--timeout 0.5` contro un IP non instradabile fallisce in ~1.5s con messaggio leggibile ed exit 1 (no traceback), invece dei ~90s del default. 38/38 test, ruff e mypy verdi.
- **v1.0.0 pubblicata** (ottavo punto, completo): `CHANGELOG.md`, bump versione, classifier PyPI `3 - Alpha` → `5 - Production/Stable`. Commit `08ecc36` pushato su `main`, tag annotato `v1.0.0` pushato. `uv build` + `twine check` PASSED, poi `uv publish` (token da `~/.pypirc`, dry-run prima del reale). **openrndt 1.0.0 è live su PyPI**: <https://pypi.org/project/openrndt/>. Verificato live: `uvx --from openrndt==1.0.0 openrndt --help` funziona da installazione pubblica pulita.
- **Coverage 89%→99%** (settimo punto) e **bug reale trovato nel farlo**: `--format <valore-invalido>` produceva un traceback completo (verificato live) — violava il principio cardine "mai uno stack trace". Fix: `ValueError` di `output.set_mode()` ora catturato nel callback `_root` di `cli.py` → messaggio leggibile + exit 2. +17 test: `tests/test_output.py` nuovo (rami table/csv irraggiungibili dalla CLI, testati chiamando `output.emit()` direttamente); percorsi di successo mai testati a livello CLI (`get` default json, `get --html`, `get --format table`, `discover` in table); `search --format compact` zero risultati; payload di risposta non-dict; parametro `--modified`; `keywords_s` come stringa singola; download senza `dctype`. Aggiunto `pytest-cov` (dev) e fixture di reset per `output_mode`/`timeout` in `conftest.py` (stesso pattern di `_reset_base_url`). Coverage residua (99%, righe 230/234 di `cli.py`): solo `main()`/`__main__` boilerplate. 55/55 test, ruff e mypy verdi.

## 2026-06-11

- **Nuovo formato `--format compact` (NDJSON per agenti).** Quarto formato di output per `search`: una riga JSON per record con i soli campi ad alto segnale (`id`, `title`, `org`, `type`, `category`, `updated`, `resources`). Pensato per far scremare molti risultati a basso consumo di token prima del `get`. Spunto dal progetto Copernicus-Services-Products-Metadata (rendering sintetico dei risultati; lì *prima* della ricerca perché catalogo locale, qui *dopo* perché catalogo remoto).
  - Libreria: `compact_results(payload)` in `search.py` — `org` da `apiso_OrganizationName_txt` (fallback `author.name`), `category` da `apiso_TopicCategory_s` (fallback keyword ISO), `resources` = dctype dei `links` (escluse rappresentazioni del metadato), dedup+sort.
  - `output.py`: aggiunto mode `compact` + branch NDJSON. `get --format compact` rifiutato come csv (dettaglio non tabellare).
  - Test: +6 (4 libreria, 2 CLI). 37/37 verdi, ruff pulito.
  - Doc: README (formati + Per agenti AI), SKILL.md, `docs/future-ideas.md` con gli altri spunti Copernicus (rerank semantico, snapshot/cronologia CI, Parquet).
- **Verifica `--bbox`** (challenge utente): il filtro funziona (semantica overlaps; 485→21 record in Sicilia, 0 in oceano). Il rumore "Toscana sotto bbox Sicilia" è dovuto a record con bbox dichiarato errato (tutta Italia `6.6,35.5,18.5,47.1`) — problema di qualità nei metadati sorgente, non del filtro.
- **Fix review PR #7** (Copilot + Greptile): SKILL elenca anche `updated` tra i campi compact; help `--format` chiarisce che `compact` è solo per `search`; docstring `emit()` csv allineata (output vuoto, non errore); `_topic_category` ora cerca la categoria ISO sia in `keywords_s` sia in `categories` (prima saltava il fallback se `keywords_s` era popolato ma senza valori ISO) +1 test; `docs/future-ideas.md` marca il compact come implementato. 38/38 verdi.
- **Nuova reference skill `references/ogc-services.md`**: guida all'esplorazione dei servizi OGC (WMS/WFS/WCS/WMTS) linkati nel catalogo RNDT con GDAL/OGR a output JSON. Punti verificati: `gdalinfo`/`ogrinfo -json` danno solo Nome+Titolo (no `queryable`/abstract → solo nel GetCapabilities, che ha tutto), `gdallocationinfo` per GetFeatureInfo, `ogr2ogr` per download vettoriale. Esempio catasto AdE (layer `fabbricati`, non `BU.Building`; WFS senza fabbricati; 3 layer queryable). Linkata da Fase 4 della SKILL.

## 2026-06-10 (continua)

- **README: sezione "Esempi di conversazione con un'AI"** per utenti GIS desktop (non CLI). 7 scenari conversation-first (domanda in linguaggio naturale → comando openrndt leggibile → URL WMS/WFS da incollare in QGIS), tutti con risultati RNDT reali e verificati live: uso suolo Emilia-Romagna (WMS getCapabilities testato 200), catasto Piemonte, ortofoto (Sardegna/Lodi/Piemonte), reticolo idrografico WFS (ISPRA/ARPA Veneto/Basilicata), 430 dataset Regione Lombardia, bbox area Bologna (40, framing onesto "sovrapposizione"), 259 frane open data. Niente jq mostrato, niente link con IP interni (bug issue #2).
- **Fix review PR #6** (Greptile + Copilot). Risolto il tema centrale: `json.JSONDecodeError` (sottoclasse di `ValueError`) su risposte 2xx con body non-JSON.
  - `get`: ora cattura `json.JSONDecodeError` → messaggio leggibile + exit 1 (prima → traceback, violava "mai stack trace").
  - `search`: separato `JSONDecodeError` (exit 1, "risposta inattesa") da `ValueError` di validazione parametri (exit 2), che prima collassavano sullo stesso exit 2 fuorviante.
  - `_http_error()`: fallback a `config.get_base_url()` quando `exc.request` manca (es. `ConnectError` senza request) → messaggio sempre self-contained; tipato `-> NoReturn`.
  - Doc: README chiarisce che i retry valgono per timeout/5xx, non per `ConnectError`; docstring `search()`/`get_item()` documentano `json.JSONDecodeError`. Rimossa fixture inutile in un test. 31/31 verdi (+2: malformed-json su search e get).

- **Allineamento ai principi "CLI per orchestrazione LLM" di opensdmx.** Fix di principio (errori leggibili, niente stack trace) + doc:
  - `cli.py`: errori di rete (`ConnectError`, `TimeoutException` dopo retry) e HTTP ora catturati via `httpx.HTTPError` → messaggio leggibile su stderr + exit 1, **niente più traceback** (era il gap principale: porta morta/no-network dumpava lo stack). Helper `_http_error()` condiviso da `search`/`get`.
  - `get --format csv` (dettaglio non tabellare) → messaggio esplicito + exit 1, **senza chiamata di rete**, invece di output vuoto silenzioso. `search` 0-risultati (csv/table) → avviso su stderr, exit 0. Rimosso anche l'exit 1 muto su payload non-dict.
  - Libreria: docstring di `search()`/`get_item()` documentano le eccezioni propagate (`httpx.HTTPError`); README sezione libreria + nuova sezione "Per agenti AI" con i principi di design.
  - `cli.py`: parametri fuori range (`--num` > 5000, `--start` < 1) ora catturano `ValueError` → messaggio leggibile + exit 2 (parametri non validi), niente traceback.
  - Decisione: **no** rename `--format`→`--output` (parità solo ortografica, contraddice CLAUDE.md) e **no** comando `which` (scope creep). 29/29 test verdi (+5: connect-error/no-traceback, csv-zero-results, get-csv-non-tabellare, invalid-num/no-traceback).

- PR #3 mergiata su main (`docs/sort-csw-limitations`). Issue aperte: #4 (data pubblicazione non ordinabile via REST), #5 (CSW `SortBy` ignorato, non conforme INSPIRE Discovery Services v3.1). Installazione CLI globale aggiornata.
- **Scoperta sort** (verificata live, cross-validata su endpoint test Esri): il sort reale è `campo:asc|desc` su campi sortable (`_s`/`_dt`/`_i`); `dateDescending`/`dateAscending` documentati NON ordinano (ignorati). Campi `text` (`title` nudo) → errore ES "Fielddata is disabled". Nessun campo data-pubblicazione indicizzato: proxy = `apiso_Modified_dt:desc`.
- **Scoperta CSW**: `/csw` ignora del tutto `<ogc:SortBy>` (qualsiasi proprietà/direzione) → non conforme INSPIRE Technical Guidance Discovery Services v3.1.
- Allineati: `codelists.py` (SORT_VALUES + note campi data), `cli.py` (help `--sort`), `search.py` (docstring), `ref/rest-api-rndt.md` (note sort + CSW), skill `SKILL.md` + `search-syntax.md` (sezione Ordinamento + filtro ente robusto). 25/25 test verdi.
- Nota qualità dati: stesso ente con molte varianti di `apiso_OrganizationName_txt` → filtrare per `EnteResponsabile_s` o prefisso id (codice IPA ente capofila).
- Skill `rndt-explorer` aggiornata con nuovi campi Lucene scoperti live: `apiso_OrganizationName_txt`, `EnteResponsabile_s`, `apiso_Type_s`, `PuntoDiContattoEmail_s`, `PuntoDiContatto_s`, `PuntoDiContattoSitoWeb_s`.
- Documentata distinzione `author.name` (username sistema) vs `apiso_OrganizationName_txt` (nome ente).
- Documentato codice IPA ricavabile dal prefisso dell'`id` (es. `r_sicili:uuid` → IPA `r_sicili`).
- Aggiunti esempi query live per filtro per organizzazione, ordinamento per data, filtro per tipo risorsa.
- PR #1 mergiata su main (`fix/item-not-found-and-internal-links`).
- Issue #2 aperta: segnalazione bug RNDT (link IP interno + 500/501 per ID inesistente).

## 2026-06-10

- Valutazione qualità (v0.1.0): punteggi per dimensione in `docs/evaluation.md`.
- Fix stale assertion in `tests/test_discover.py`: aggiunto `lucene_fields` al set atteso.
- Rimossa dipendenza `pydantic` da `pyproject.toml` (non usata).
- Rimossa variabile morta `last_exc` in `client.py` (ruff F841).
- Gestione `httpx.HTTPStatusError` in `cli.py` (search + get): messaggio leggibile su stderr invece di traceback.
- Sostituito `assert isinstance(payload, dict)` con check esplicito in `cli.py`.
- Nuovi test retry in `tests/test_retry.py`: 503→200 (retry ok) e 3×503 (propaga errore). Totale: 21/21 test verdi.

## 2026-05-27

- Bootstrap progetto: `pyproject.toml`, `LICENSE` MIT, `.python-version` 3.12, `.gitignore`, `CLAUDE.md`, `LOG.md`.
- PRD ripensato e formalizzato (v0.1 read-only: `search`, `get`, `discover`).
- Endpoint produzione confermato live: `https://geodati.gov.it/RNDT/rest/metadata/search` → HTTP 200, 23.580 record nel catalogo.
- Endpoint `item/{id}` JSON/XML/HTML verificati live (HTTP 200).
- Cartella `ref/` con spec `gpt_api.json` (sito di test Esri Geoportal Server) e doc estratta dalla pagina ufficiale.
- CLI implementata: `src/openrndt/{config,client,codelists,search,item,output,cli}.py` + entry point Typer `openrndt`. Installata in editable nel venv `~/.venvs/data`.
- 19 test pytest verdi (HTTP mockato con `respx`, fixture reali in `tests/fixtures/`).
- Skill `rndt-explorer` con SKILL.md (137 righe, 4 fasi) + 5 references verticali (categories, search-syntax, result-structure, output-formats, workflows).
- **Bug RNDT scoperti durante validazione** (documentati in `tmp/bugs-incoerenze.md`):
  1. Parametro `dataCategory` documentato non filtra — fix: traduzione automatica `--data-category` → `q=keywords_s:VAL` lato CLI.
  2. Combinazione `time` + `q` su campo specifico → 0 risultati.
  3. Campo `updated` riflette reindex catalogo, non data dataset.
  4. `total` di tipo variabile (int o `{value, relation}`).
  5. Confusione `geodati.gov.it` vs `gpt.geocloud.com`.
- Piano completo in `/home/aborruso/.claude/plans/studia-questo-prd-md-mettilo-partitioned-papert.md`.
- Installazione globale via `uv tool install /home/aborruso/git/idee/openrndt/` → binario in `~/.local/bin/openrndt` (venv isolato). Aggiornamento: `uv tool install --reinstall <path>`. Disinstallazione: `uv tool uninstall openrndt`.
