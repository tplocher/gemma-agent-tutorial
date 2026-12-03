"""Pack an agent package folder into submission.zip (files at the zip root) and run basic checks.

Usage:  python make_submission.py PACKAGE_DIR [OUTPUT_ZIP]
"""
import hashlib
import sys
import zipfile
from pathlib import Path

ALLOWED = {".yaml", ".yml", ".md", ".txt", ".py", ".json", ".safetensors"}   # HARNESS_README 2.4
LIMIT = 3 * 1024 ** 3                                                          # < 3 GiB unpacked


def pack(package, output="submission.zip"):
    package = Path(package)
    files = sorted(p for p in package.rglob("*") if p.is_file() or p.is_symlink())
    assert (package / "agent.yaml").is_file(), "agent.yaml must be at the package root"
    assert not any(p.is_symlink() for p in files), "symlinks are rejected"
    bad = [str(p) for p in files if p.suffix not in ALLOWED]
    assert not bad, f"extensions not allowed: {bad}"
    size = sum(p.stat().st_size for p in files)
    assert size < LIMIT, f"package is {size} bytes"
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, path.relative_to(package).as_posix())
    digest = hashlib.sha256(Path(output).read_bytes()).hexdigest()
    print(f"{output}: {len(files)} files, {size} bytes unpacked, sha256 {digest}")
    for path in files:
        print("  ", path.relative_to(package))


if __name__ == "__main__":
    pack(sys.argv[1], *sys.argv[2:3])
