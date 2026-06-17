from __future__ import annotations

import buildamericaindex.scripts.python as scripts_python


def test_python_scripts_package_imports() -> None:
    assert (
        scripts_python.__doc__
        == "Python scripts for reproducible Build America Index artifacts."
    )
