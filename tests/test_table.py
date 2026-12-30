"""`--format table` di `search`: una riga per scheda, id intero (#61)."""

import httpx
import pytest
import respx
from typer.testing import CliRunner

from openrndt.cli import app
from openrndt.config import DEFAULT_BASE_URL

runner = CliRunner()
URL = f"{DEFAULT_BASE_URL}/rest/metadata/search"
IDS = ["C_F205:SIT_CENTRALE_M191081001:20161013", "c_l219:a883ab12-e713-41fe-b2a2-34c7756dc4e2"]
LONG_ID = "x:" + "a" * 184


def _record(id_: str) -> dict:
    return {
        "id": id_,
        "title": "1910 Milano: Carta Tecnica Comunale - scala 1:5000 (SERIE) - 1910 Milano: Municipal\nBase Map [a capo]",
        "author": {"name": "bruno.monti"},
        "bbox": {"xmin": 9.04, "ymin": 45.38, "xmax": 9.278, "ymax": 45.536},
        "_source": {
            "EnteResponsabile_s": "Comune di Milano - Direzione Innovazione Tecnologica e Digitale",
            "apiso_Modified_dt": "2016-10-13T00:00:00Z",
            "isOpendata": "https://creativecommons.org/licenses/by/4.0/deed.it",
        },
    }


def _table(ids: list[str], width: int, *args: str, fmt: str = "table") -> str:
    payload = {"total": len(ids), "num": len(ids), "results": [_record(i) for i in ids]}
    respx.get(URL).mock(return_value=httpx.Response(200, json=payload))
    result = runner.invoke(app, ["--format", fmt, "search", *args], env={"COLUMNS": str(width)})
    assert result.exit_code == 0, result.output
    return result.stdout


@respx.mock
@pytest.mark.parametrize("width", [80, 130, 200])
def test_one_line_per_record_with_whole_id(width):
    out = _table(IDS, width)
    rows = [line for line in out.splitlines() if line.startswith("│")]
    assert len(rows) == len(IDS)
    for id_, row in zip(IDS, rows, strict=True):
        assert id_ in row and "T00:00" not in row and "sì" in row
        assert ("2016-10-13" in row) is (width > 80)
    assert "bruno.monti" not in out and "45.38" not in out


@respx.mock
def test_table_fits_terminal_and_cuts_with_ellipsis():
    out = _table(IDS, 130)
    assert max(len(line) for line in out.splitlines()) <= 130
    assert "1910 Milano: Carta" in out and "…" in out


@respx.mock
def test_narrow_terminal_says_which_columns_are_hidden():
    out = _table(IDS, 80)
    assert max(len(line) for line in out.splitlines()) <= 80
    assert "colonne nascoste: license, org, updated" in out
    assert "data della scheda" not in out
    wide = _table(IDS, 130)
    assert "nascoste" not in wide and "data della scheda" in wide


@respx.mock
def test_very_long_id_stays_whole_with_every_column():
    out = _table([LONG_ID, *IDS], 100)
    assert LONG_ID in out and "license" in out and "nascoste" not in out


@respx.mock
def test_csv_and_profiles_keep_their_columns():
    header = _table(IDS, 130, fmt="csv").splitlines()[0]
    assert "author" in header and "bbox" in header
    assert "bbox" in _table(IDS, 400, "--profile", "gis")
