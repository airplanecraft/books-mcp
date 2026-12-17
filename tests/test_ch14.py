"""Check the host templates, wheel metadata and two offline exercises.
Book: Chapter 14, section 14.4
Run: python -m pytest -q tests/test_ch14.py
"""
import json
import tomllib
from pathlib import Path


def test_host_templates():
    base = Path("ch14/hosts")
    configs = [json.loads((base / name).read_text())[root]["brackenfold"]
               for name, root in [("claude-code.json", "mcpServers"),
                                  ("vscode.json", "servers"), ("cursor.json", "mcpServers")]]
    configs.append(tomllib.loads((base / "codex.toml").read_text())["mcp_servers"]["brackenfold"])
    for settings in configs:
        assert settings["command"] == "uvx"
        assert settings["args"] == configs[0]["args"]


def test_metadata_and_exercises():
    project = tomllib.loads(Path("pyproject.toml").read_text())["project"]
    metadata = json.loads(Path("server.json").read_text())
    package = metadata["packages"][0]
    assert package["identifier"] == project["name"]
    assert metadata["version"] == package["version"] == project["version"]
    entry, *data = Path("solutions/ch14_ex1.txt").read_text().splitlines()
    assert project["scripts"]["brackenfold-mcp"] == entry
    assert all(Path(file).is_file() for file in data)
    changed = json.loads(Path("solutions/ch14_ex2.json").read_text())
    original = json.loads(Path("ch14/hosts/vscode.json").read_text())
    assert changed["servers"]["garden"] == original["servers"]["brackenfold"]
