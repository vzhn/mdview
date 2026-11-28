"""Rendering tests. They need the GTK/WebKit introspection data but no display."""

import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "mdview", Path(__file__).resolve().parent.parent / "mdview.py"
)
assert _spec and _spec.loader
mdview = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mdview)


def test_table_and_strikethrough() -> None:
    out = mdview.render("a | b\n--|--\n1 | 2\n\n~~gone~~", "t")
    assert "<table>" in out
    assert "<s>gone</s>" in out


def test_task_list() -> None:
    out = mdview.render("- [x] done\n- [ ] todo\n", "t")
    assert out.count('type="checkbox"') == 2
    assert out.count("checked") == 1


def test_code_is_highlighted() -> None:
    out = mdview.render("```python\ndef f():\n    pass\n```\n", "t")
    assert '<span class="k">def</span>' in out


def test_unknown_language_falls_back_to_plain_code() -> None:
    out = mdview.render("```nosuchlang\n<x>\n```\n", "t")
    assert "&lt;x&gt;" in out


def test_title_is_escaped() -> None:
    assert "<title>a&lt;b</title>" in mdview.render("", "a<b")
