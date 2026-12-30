"""Output dispatcher: json | table | csv | compact."""

from __future__ import annotations

import csv
import io
import json
import sys
from typing import Any, Iterable

from rich.cells import cell_len
from rich.console import Console
from rich.table import Table
from rich.text import Text

_output_mode: str = "json"
_mode_explicit: bool = False
_console = Console()

# Colonne che la tabella a una riga per record può accorciare, con la larghezza minima. Le altre restano intere.
_SHRINKABLE = {"title": 20, "org": 16, "license": 12}
# In un terminale stretto escono in quest'ordine, finché la tabella ci sta.
_DROPPABLE = ("license", "org", "updated")


def set_mode(mode: str, *, explicit: bool = True) -> None:
    """Imposta il formato corrente.

    `explicit=False` marca il formato come valore di default (nessun `--format`
    da riga di comando): i comandi possono allora sceglierne uno più adatto.
    """
    global _output_mode, _mode_explicit
    if mode not in {"json", "table", "csv", "compact"}:
        raise ValueError(f"Formato non supportato: {mode}")
    _output_mode = mode
    _mode_explicit = explicit


def get_mode() -> str:
    return _output_mode


def is_mode_explicit() -> bool:
    """True se il formato corrente è stato richiesto esplicitamente."""
    return _mode_explicit


def _print_one_line_table(rows: list[dict[str, Any]], title: str | None, caption: str | None) -> None:
    """Una riga per record: `title`, `org` e `license` si accorciano, il resto (l'id) resta intero.

    In un terminale stretto escono le colonne di `_DROPPABLE`, e la didascalia lo dice. Se nemmeno
    così ci sta, la tabella esce dal terminale: un id spezzato non si può copiare (#61).
    """
    cells = [{k: "" if v is None else " ".join(str(v).split()) for k, v in row.items()} for row in rows]
    longest = {k: max(cell_len(k), *(cell_len(row[k]) for row in cells)) for k in cells[0]}
    widths = {k: min(n, _SHRINKABLE.get(k, n)) for k, n in longest.items()}

    def total(columns: dict[str, int]) -> int:
        return 3 * len(columns) + 1 + sum(columns.values())  # bordi e spazi ai lati di ogni colonna

    dropped: list[str] = []
    fitting = dict(widths)
    for key in _DROPPABLE:
        if total(fitting) > _console.width and fitting.pop(key, None) is not None:
            dropped.append(key)
    if dropped and total(fitting) <= _console.width:
        widths = fitting
        if caption and caption.split(" ")[0] in dropped:
            caption = None  # spiega una colonna che non c'è più
        caption = "\n".join(filter(None, [caption, f"terminale stretto, colonne nascoste: {', '.join(dropped)}"]))
    spare = _console.width - total(widths)
    while spare > 0 and (growing := [k for k in _SHRINKABLE if k in widths and widths[k] < longest[k]]):
        for k in growing[:spare]:
            widths[k] += 1
            spare -= 1
    table = Table(title=title, caption=caption)
    for key, width in widths.items():
        table.add_column(key, width=width, no_wrap=True, overflow="ellipsis")
    for row in cells:
        table.add_row(*(Text(row[key]) for key in widths))
    # `Console.print` non supera la larghezza del terminale: per uscirne serve una console più larga.
    console = _console if total(widths) <= _console.width else Console(width=total(widths))
    console.print(table)


def emit(
    data: Any,
    *,
    table_rows: Iterable[dict[str, Any]] | None = None,
    table_title: str | None = None,
    table_caption: str | None = None,
    one_line: bool = False,
) -> None:
    """Stampa `data` rispettando il formato corrente.

    - `json`: serializza `data` con indentazione.
    - `table`: usa `table_rows` (lista di dict piatti) se fornita, altrimenti pretty-print del JSON.
      Con `one_line` ogni record sta su una riga e l'id resta intero.
    - `csv`: scrive `table_rows` se fornita, altrimenti output vuoto.
    - `compact`: scrive `table_rows` come NDJSON (una riga JSON per record).
    """
    if _output_mode == "json":
        sys.stdout.write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
        return

    if _output_mode == "compact":
        rows = list(table_rows) if table_rows is not None else []
        for row in rows:
            sys.stdout.write(json.dumps(row, ensure_ascii=False) + "\n")
        return

    if _output_mode == "table":
        if table_rows is None:
            _console.print_json(data=data)
            return
        rows = list(table_rows)
        if not rows:
            _console.print("[dim]nessun risultato[/dim]")
            return
        if one_line:
            _print_one_line_table(rows, table_title, table_caption)
            return
        table = Table(title=table_title, caption=table_caption, show_lines=False)
        for key in rows[0].keys():
            table.add_column(key, overflow="fold")
        for row in rows:
            table.add_row(*[str(v) if v is not None else "" for v in row.values()])
        _console.print(table)
        return

    if _output_mode == "csv":
        rows = list(table_rows) if table_rows is not None else []
        if not rows:
            sys.stdout.write("")
            return
        buf = io.StringIO()
        writer = csv.DictWriter(buf, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
        sys.stdout.write(buf.getvalue())
        return


def emit_text(text: str) -> None:
    """Scrive testo grezzo (XML/HTML/CSV) su stdout — bypassa il dispatcher."""
    sys.stdout.write(text)
    if not text.endswith("\n"):
        sys.stdout.write("\n")
