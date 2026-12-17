"""Read the wheel a host will install and check its launch command and data files.
Book: Chapter 14, section 14.1
Run: python -m ch14.inspect_wheel
"""
import configparser
import sys
from pathlib import Path
from zipfile import ZipFile


# region: inspect
def inspect(path: Path) -> None:
    with ZipFile(path) as archive:
        files = archive.namelist()
        entry = next(name for name in files if name.endswith(".dist-info/entry_points.txt"))
        scripts = configparser.ConfigParser()
        scripts.read_string(archive.read(entry).decode())
        print("command:", scripts["console_scripts"]["brackenfold-mcp"])
        for name in ("brackenfold/descriptions.yaml", "brackenfold/data/plants.csv"):
            print(name, "present" if name in files else "MISSING")
        unwanted = [name for name in files if ".env" in Path(name).parts
                    or ".state" in Path(name).parts or "replay" in Path(name).parts]
        print("private files:", len(unwanted))
# endregion


if __name__ == "__main__":
    inspect(Path(sys.argv[1]) if sys.argv[1:] else next(Path("dist").glob("*.whl")))
