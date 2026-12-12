"""Install the pinned portable Tectonic compiler inside ignored tools/.local/ only."""

import argparse
import io
import json
import platform
import tarfile
import urllib.request
import zipfile
from hashlib import sha256
from pathlib import Path

VERSION = "0.17.0"
RELEASE = "https://github.com/tectonic-typesetting/tectonic/releases/download/tectonic%40{v}/tectonic-{v}-"
# (system, machine) -> (release asset suffix, SHA-256 published with the release)
TARGETS = {
    ("windows", "x86_64"): (
        "x86_64-pc-windows-msvc.zip",
        "f61ce51f0b0ade1015b7de7ef368541c5424e9756ecbd0d7af97d6d48030845f",
    ),
    ("darwin", "arm64"): (
        "aarch64-apple-darwin.tar.gz",
        "a3f1cac7c5678f01661a92212f58480ae3b0634115d880dbc59e2953ded45667",
    ),
    ("darwin", "x86_64"): (
        "x86_64-apple-darwin.tar.gz",
        "7c90ef5b6ddb1eb1937e4337add5237b79338e4b9676459fa91187d24d6cdf80",
    ),
    ("linux", "arm64"): (
        "aarch64-unknown-linux-musl.tar.gz",
        "b10954a95404f3ab2328d2fa59a5ebab8e657f893fab096f98be8db7c0c979b8",
    ),
    ("linux", "x86_64"): (
        "x86_64-unknown-linux-musl.tar.gz",
        "8533d07f9ccbd7a65824b9e0459041bca34af1eb33daba48f59215593753a3b7",
    ),
}
ARCHITECTURES = {"amd64": "x86_64", "x86_64": "x86_64", "arm64": "arm64", "aarch64": "arm64"}


def release_target(system: str, machine: str) -> tuple[str, str] | None:
    """Return the pinned archive URL and checksum for this platform, if there is one."""
    target = TARGETS.get((system.lower(), ARCHITECTURES.get(machine.lower(), "")))
    if target is None:
        return None
    suffix, checksum = target
    return RELEASE.format(v=VERSION) + suffix, checksum


def extract_executable(archive_bytes: bytes, url: str) -> tuple[str, bytes]:
    """Read only the single compiler binary; never unpack the archive onto disk."""
    name = "tectonic.exe" if url.endswith(".zip") else "tectonic"
    buffer = io.BytesIO(archive_bytes)
    if url.endswith(".zip"):
        with zipfile.ZipFile(buffer) as archive:
            matches = [item for item in archive.namelist() if Path(item).name == name]
            if len(matches) == 1:
                return name, archive.read(matches[0])
    else:
        with tarfile.open(fileobj=buffer, mode="r:gz") as archive:
            members = [m for m in archive.getmembers() if m.isfile() and Path(m.name).name == name]
            if len(members) == 1:
                return name, archive.extractfile(members[0]).read()
    raise SystemExit(f"Expected exactly one {name} in the verified archive")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--if-missing", action="store_true", help="Keep an available compiler")
    args = parser.parse_args()
    if args.if_missing:
        from exam_baseline.config import Settings
        from exam_baseline.pipeline.rendering.compiler import find_compiler

        configured = Settings().latex_compiler
        if find_compiler(configured):
            return
        if configured:
            raise SystemExit("EXAM_LATEX_COMPILER does not point to an available executable.")
    release = release_target(platform.system(), platform.machine())
    if release is None:
        raise SystemExit("Install XeLaTeX/LuaLaTeX/Tectonic on PATH or set EXAM_LATEX_COMPILER.")
    url, checksum = release
    target = Path(__file__).resolve().parents[1] / "tools/.local/tectonic"
    target.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(url, headers={"User-Agent": "ASTRA-local-compiler-setup"})
    with urllib.request.urlopen(request, timeout=120) as response:
        archive_bytes = response.read()
    if sha256(archive_bytes).hexdigest() != checksum:
        raise SystemExit("Compiler archive checksum mismatch; nothing was installed")
    name, executable = extract_executable(archive_bytes, url)
    path = target / name
    partial = target / f"{name}.part"
    partial.write_bytes(executable)
    partial.chmod(0o755)
    partial.replace(path)
    (target / "manifest.json").write_text(
        json.dumps(
            {
                "version": VERSION,
                "source": url,
                "archive_sha256": checksum,
                "executable_sha256": sha256(executable).hexdigest(),
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Installed Tectonic {VERSION}: {path}")
    print("The first local compile downloads TeX support packages; exam source stays local.")


if __name__ == "__main__":
    main()
