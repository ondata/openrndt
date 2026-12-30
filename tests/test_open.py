"""Filtro sui dati aperti (`open_data`, `--open`) e valori di `--sort` in `discover`."""

import json

import httpx
import pytest
import respx
from typer.testing import CliRunner

from openrndt import geolibre_search_url, search
from openrndt.cli import app
from openrndt.codelists import SORT_VALUES
from openrndt.config import DEFAULT_BASE_URL

runner = CliRunner()
URL = f"{DEFAULT_BASE_URL}/rest/metadata/search"


def _route() -> respx.Route:
    return respx.get(URL).mock(return_value=httpx.Response(200, json={"total": 0, "results": []}))


@respx.mock
def test_search_open_data_clause_in_and():
    route = _route()
    search(open_data=True, num=1)
    assert route.calls.last.request.url.params["q"] == "_exists_:isOpendata"
    search(q="frane", open_data=True, num=1)
    assert route.calls.last.request.url.params["q"].endswith(" AND _exists_:isOpendata")
    search(num=1)
    assert "q" not in route.calls.last.request.url.params


def test_geolibre_link_translates_open_data():
    link = geolibre_search_url(q="frane", open_data=True)
    assert "&rndtOpen=1" in link["url"] and link["untranslated"] == []
    assert "rndtOpen" not in geolibre_search_url(q="frane")["url"]
    # Con l'id il plugin apre quella scheda: il filtro non conta, e senza filtro non va nominato.
    assert geolibre_search_url(item_id="a:1", open_data=True)["untranslated"] == ["open_data"]
    assert geolibre_search_url(item_id="a:1")["untranslated"] == []


@respx.mock
@pytest.mark.parametrize("command", ["search", "footprints"])
def test_cli_open(command):
    route = _route()
    result = runner.invoke(app, [command, "--open"])
    assert result.exit_code == 0, result.output
    assert route.calls[0].request.url.params["q"] == "_exists_:isOpendata"
    assert "--open" in result.stderr


@respx.mock
def test_cli_open_with_id_names_the_flag():
    respx.get(URL).mock(return_value=httpx.Response(200, json={"total": 1, "results": [{"id": "a:1"}]}))
    result = runner.invoke(app, ["search", "--id", "a:1", "--open", "--geolibre-link"])
    assert result.exit_code == 0, result.output
    assert "--open" in result.stderr and "--open-data" not in result.stderr


def test_discover_lists_official_sort_values():
    result = runner.invoke(app, ["discover", "--what", "sort_values"])
    assert {"title:asc", "title:desc", "relevance"} <= set(json.loads(result.stdout))
    assert "Ignorato" not in SORT_VALUES["relevance"]
