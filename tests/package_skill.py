"""Build one portable skill from an explicit allowlist and test it after extraction."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

import yaml

ROOT = Path(__file__).resolve().parents[1]
NAME = "amazon-profit-analyzer"
VERSION = "1.0.0"
FILES = """
LICENSE
README.md
SKILL.md
assets/base.json
assets/demo.csv
assets/demo.xlsx
assets/sku-template.csv
references/dialogue.md
references/formulas.md
references/mapping.md
references/privacy.md
references/schemas/mapping.schema.json
references/schemas/request.schema.json
references/schemas/result.schema.json
scripts/batch.py
scripts/engine.py
scripts/inputs.py
scripts/main.py
scripts/report.py
scripts/scenarios.py
scripts/verify.py
""".split()


def run(folder, *args, bare=False):
    cmd = [sys.executable, "-B"]
    if bare:
        cmd.append("-S")
    proc = subprocess.run(
        [*cmd, "scripts/main.py", *args], cwd=folder, check=True, capture_output=True
    )
    return json.loads(proc.stdout)


def smoke(folder, work):
    example = run(folder, "run", "--request", "assets/base.json", "--out", work / "one", bare=True)
    item = example["items"][0]
    assert example["verification"]["passed"]
    assert item["display_values"]["unit_profit"] == "$6.00"
    assert item["metrics"]["break_even"]["minimum_price"] == "22.95"
    assert [x["display_values"]["unit_profit"] for x in item["scenarios"]] == ["$1.91", "-$1.25"]
    for fmt in ("csv", "xlsx"):
        src = "assets/demo." + fmt
        preview, batch = work / ("preview-" + fmt), work / fmt
        bare = fmt == "csv"
        run(folder, "inspect", "--input", src, "--out", preview, bare=bare)
        result = run(
            folder, "batch", "--input", src, "--preview", preview / "preview.json",
            "--out", batch, "--format", fmt, bare=bare
        )
        assert result["status"] == "partial"
        assert result["counts"] == {"OK": 3, "UNIT_ONLY": 1, "INVALID": 1, "REVIEW": 0, "EXCLUDED": 0}
        totals = {g["currency"]: g["contribution"] for g in result["groups"]}
        assert totals == {"EUR": "40.00", "USD": "550.00"}
        check = run(folder, "verify", "--run", batch, "--input", src, bare=bare)
        assert check["verification"]["passed"]


def build():
    if not __debug__:
        raise RuntimeError("Run without Python optimization so all checks are active")
    src = ROOT / "skills" / NAME
    assert not src.is_symlink() and src.resolve().is_relative_to(ROOT)
    actual = {p.relative_to(src).as_posix() for p in src.rglob("*") if p.is_file()
              and not ("__pycache__" in p.parts and p.suffix == ".pyc")}
    assert actual == set(FILES), actual.symmetric_difference(FILES)
    assert not any(p.is_symlink() for p in src.rglob("*"))
    header, body = (src / "SKILL.md").read_text("utf-8").split("---", 2)[1:]
    meta = yaml.safe_load(header)
    assert meta["name"] == src.name and meta["metadata"]["version"] == VERSION
    assert 0 < len(meta["description"]) <= 1024 and len(body) > 200
    assert all(isinstance(v, str) for v in meta["metadata"].values())
    assert meta.get("license") == "MIT"
    assert (src / "LICENSE").read_bytes() == (ROOT / "LICENSE").read_bytes()
    dist = ROOT / "dist"
    assert not dist.is_symlink()
    dist.mkdir(exist_ok=True)
    filename = f"{NAME}-v{VERSION}.zip"
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        archive = work / filename
        with zipfile.ZipFile(archive, "x") as z:
            for name in FILES:
                info = zipfile.ZipInfo(NAME + "/" + name, (2026, 12, 25, 0, 0, 0))
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                z.writestr(info, (src / name).read_bytes(), compress_type=zipfile.ZIP_DEFLATED)
        with zipfile.ZipFile(archive) as z:
            assert z.namelist() == [NAME + "/" + f for f in FILES]
            assert z.testzip() is None
            z.extractall(work)
        for name in FILES:
            assert (work / NAME / name).read_bytes() == (src / name).read_bytes()
        smoke(work / NAME, work)
        content = archive.read_bytes()
        checksum = hashlib.sha256(content).hexdigest()
        for path, data in [(dist / filename, content),
                           (dist / (filename + ".sha256"), f"{checksum}  {filename}\n".encode())]:
            if path.is_symlink() or (path.exists() and path.read_bytes() != data):
                raise FileExistsError(f"Preserve the previous artifact first: {path}")
            if not path.exists():
                path.write_bytes(data)
        print(f"{filename}  {len(content)} bytes  SHA256 {checksum}")
        print("Clean extraction, JSON, CSV and XLSX passed")


if __name__ == "__main__":
    build()
