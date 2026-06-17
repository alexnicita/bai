from __future__ import annotations

import runpy
from pathlib import Path

from buildamericaindex.scripts.python import setup


def test_setup_prints_example_urls(capsys) -> None:
    setup.main()

    output = capsys.readouterr().out
    assert "statemonthly_202604.xls" in output
    assert "cbsamonthly_202604.xls" in output


def test_setup_module_main_guard(capsys) -> None:
    runpy.run_path(Path(setup.__file__), run_name="__main__")

    assert "statemonthly_202604.xls" in capsys.readouterr().out
