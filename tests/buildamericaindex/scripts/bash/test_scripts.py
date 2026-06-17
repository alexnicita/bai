from __future__ import annotations

import os
from pathlib import Path


def test_bash_scripts_are_packaged_and_executable() -> None:
    root = Path(__file__).resolve().parents[4]
    scripts_dir = root / "buildamericaindex" / "scripts" / "bash"
    expected = {
        "build-docker.sh",
        "install.sh",
        "run-docker-dev.sh",
        "run-docker.sh",
        "start-dev.sh",
    }

    assert {path.name for path in scripts_dir.glob("*.sh")} == expected
    for script in scripts_dir.glob("*.sh"):
        assert script.read_text(encoding="utf-8").startswith("#!/usr/bin/env bash")
        assert os.access(script, os.X_OK)
