"""`scripts/verifica_segnalazioni.py` senza rete: come una prova diventa uno stato."""

import importlib.util
import sys
from pathlib import Path

import httpx
import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "verifica_segnalazioni.py"
spec = importlib.util.spec_from_file_location("verifica_segnalazioni", SCRIPT)
assert spec and spec.loader
script = importlib.util.module_from_spec(spec)
sys.modules["verifica_segnalazioni"] = script
spec.loader.exec_module(script)


@pytest.mark.parametrize(
    ("da_verificare", "presente", "stato"),
    [(True, True, "aperta"), (True, False, "RISOLTA"), (False, False, "ok"), (False, True, "TORNATA")],
)
def test_stato_dalla_prova(da_verificare, presente, stato):
    assert script.verifica(script.Segnalazione("x", "x", da_verificare, lambda: (presente, "visto"))) == (stato, "visto")


@pytest.mark.parametrize("errore", [httpx.ReadTimeout("lento"), ValueError("risposta inattesa"), KeyError("total")])
def test_prova_fallita_non_e_mai_risolta(errore):
    def prova():
        raise errore

    assert script.verifica(script.Segnalazione("x", "x", True, prova))[0] == "NON CONCLUSA"


def test_punti_unici_e_risolte_con_nota():
    punti = [s.punto for s in script.SEGNALAZIONI]
    assert len(punti) == len(set(punti))
    assert all(s.nota.startswith("risolta") for s in script.SEGNALAZIONI if not s.da_verificare)


@pytest.mark.parametrize(
    ("testo", "atteso"),
    [
        (f"Ultima modifica: {script.PAGINA_VISTA} La ricerca", "invariata"),
        ("Ultima modifica: 15/01/2027 La ricerca", "CAMBIATA il 15/01/2027"),
        ("La ricerca", "NON CONCLUSA"),
    ],
)
def test_data_della_pagina(monkeypatch, testo, atteso):
    monkeypatch.setattr(script, "pagina", lambda: testo)
    assert atteso in script.data_pagina()


def test_pagina_irraggiungibile_non_e_invariata(monkeypatch):
    def lenta():
        raise httpx.ReadTimeout("lento")

    monkeypatch.setattr(script, "pagina", lenta)
    assert "NON CONCLUSA" in script.data_pagina()
