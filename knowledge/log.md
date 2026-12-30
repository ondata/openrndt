# Knowledge Bundle — Update Log

## 2026-12-30

* **Update**: [cli/search.md](/cli/search.md) — `--format table`, una riga per scheda con l'id intero (issue #61).
* **Update**: [cli/search.md](/cli/search.md), [cli/footprints.md](/cli/footprints.md), [library/python-api.md](/library/python-api.md) — `--open` / `open_data`; valori di `--sort`.
* **Update**: [api/known-issues.md](/api/known-issues.md) — riverifica delle segnalazioni, pagina ufficiale del 6 novembre 2026, `scripts/verifica_segnalazioni.py`.
* **Update**: [api/known-issues.md](/api/known-issues.md) — punto 8 delle segnalazioni ad AgID, `_id` diverso dal fileid: misura sull'intero catalogo (issue #48).
* **Update**: [api/known-issues.md](/api/known-issues.md) — prefisso IPA da `apiso_Identifier_s`, non dall'`_id` (issue #58).
* **Update**: [cli/resources.md](/cli/resources.md), [cli/get.md](/cli/get.md), [library/python-api.md](/library/python-api.md) — layer ArcGIS REST, regole del link, misure (issue #33).
* **Update**: [cli/get.md](/cli/get.md) — cosa vuol dire `geolibre_map_url` `null`, e la scheda del servizio collegato via `apiso_OperatesOn_s`.
* **Update**: [cli/resources.md](/cli/resources.md), [library/python-api.md](/library/python-api.md) — senza `--probe`, oltre 20 layer per servizio nessuna prova e avviso; `probe_limit` in `list_layers`.

## 2026-11-26

* **Update**: [cli/resources.md](/cli/resources.md) — `--probe`: GetMap di prova per layer WMS, campi `getmap`/`getmap_error`, scelta dei layer della scheda, limiti di scala (issue #31).
* **Update**: [library/python-api.md](/library/python-api.md) — `list_layers(probe=, record_type=)`, `wms_getmap_check_url`, `probe_wms_layer`, `min_scale`/`max_scale`.

## 2026-11-08

* **Update**: [cli/search.md](/cli/search.md), [cli/footprints.md](/cli/footprints.md), [cli/discover.md](/cli/discover.md), [library/python-api.md](/library/python-api.md) — `--inspire-theme`, `--inspire-cluster`, `discover --what inspire_themes`, `inspire_tree`.
* **Update**: [api/known-issues.md](/api/known-issues.md) — valori di `INSPIRETheme_s` e Requisito 1.4.

## 2026-11-01

* **Update**: [cli/get.md](/cli/get.md) — `geolibre_map_url`, `--no-map-link`, id e fileid.
* **Update**: [cli/resources.md](/cli/resources.md) — WMTS in `--layers`: griglia Web Mercator, template, CORS, campi `kind`/`tile_url`/`cors`.
* **Update**: [library/python-api.md](/library/python-api.md) — `geolibre_map_url`, funzioni WMTS, `catalog_ids_for_fileid`.
* **Update**: [api/known-issues.md](/api/known-issues.md) — `_id` diverso dal fileid e tipo di servizio dichiarato diverso dall'URL (AGEA).

## 2026-07-17

* **Update**: [api/known-issues.md](/api/known-issues.md), [skill.md](/skill.md) — audit live della skill rndt-explorer: il sort su `title` ora funziona (API cambiata), `dateDescending` riconfermato rotto; skill aggiornata (workflow corretti, campo `apiso_PublicationDate_dt` inesistente rimosso, formato compact documentato, nuovo workflow data journalist).
* **Update**: [project.md](/project.md) — versione 1.0.0, roadmap produzione completata (`CHANGELOG.md` nel repository).
* **Update**: [conventions/testing.md](/conventions/testing.md), [conventions/error-handling.md](/conventions/error-handling.md) — coverage 89%→99% (17 test nuovi, `tests/test_output.py`); bug reale trovato e corretto: `--format` invalido produceva un traceback, ora messaggio leggibile + exit 2.
* **Update**: [cli/index.md](/cli/index.md), [conventions/error-handling.md](/conventions/error-handling.md), [architecture.md](/architecture.md) — documentata la nuova opzione globale `--timeout` (stesso pattern di `--base-url`, override in `config.py`).
* **Update**: [conventions/testing.md](/conventions/testing.md) — aggiunta sezione CI: `.github/workflows/ci.yml` esegue ruff/mypy/pytest su push/PR, matrice Python 3.12/3.13.
* **Update**: [conventions/testing.md](/conventions/testing.md) estesa a "Testing e qualità statica": aggiunto `mypy --strict` (config in `pyproject.toml`), con le regole pratiche emerse (non propagare `Any` da `response.json()`, generics sempre parametrizzati, non riusare variabili con tipi diversi nello stesso scope).
* **Initialization**: creato il bundle OKF con la struttura iniziale: [project](/project.md), [architecture](/architecture.md), [skill](/skill.md), sezioni [cli/](/cli/index.md), [library/](/library/index.md), [api/](/api/index.md), [conventions/](/conventions/index.md).
