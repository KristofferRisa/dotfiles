"""Add missing Codex TUI defaults while preserving the user's TOML text."""
import os
import re
import sys
import tempfile
from itertools import chain
from pathlib import Path

try:
    import tomllib
except ImportError:
    try:
        import tomli as tomllib
    except ImportError:
        print("Skipping Codex status line (requires Python 3.11+ or tomli)")
        sys.exit(0)


def configure(path, dry_run):
    if path.is_symlink() or (path.exists() and not path.is_file()):
        print("Skipping Codex status line (config.toml is not a regular file)")
        return
    original = path.read_bytes() if path.exists() else b""
    source = original.decode()
    expected = tomllib.loads(source)
    tui = expected.setdefault("tui", {})
    if not isinstance(tui, dict):
        print("Skipping Codex status line (tui is not a table)")
        return
    defaults = Path(__file__).with_name("tui.toml").read_text()
    lines = []
    for line in defaults.splitlines():
        for key, value in tomllib.loads(line).items():
            if key in tui:
                print(f"Codex tui.{key} already set")
            else:
                tui[key] = value
                lines.append(line)
                if dry_run:
                    print(f"would set Codex tui.{key}")
    if dry_run or not lines:
        return

    # Try each apparent header. A header inside a multiline string is data.
    header = r"""^[ \t]*\[[ \t]*(?:tui|"tui"|'tui')[ \t]*\][ \t]*(?:\#[^\n]*)?\r?$"""
    positions = [m.end() for m in re.finditer(header, source, re.M)]
    block = "\n".join(lines)
    candidates = (source[:i] + "\n" + block + "\n" + source[i:] for i in positions)
    for candidate in chain(candidates, [source + "\n[tui]\n" + block + "\n"]):
        try:
            if tomllib.loads(candidate) == expected:
                break
        except tomllib.TOMLDecodeError:
            pass
    else:
        print("Skipping Codex status line (existing TUI table requires a manual edit)")
        return

    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        try:
            tmp.write(candidate.encode())
            tmp.close()
            if (path.read_bytes() if path.exists() else b"") != original:
                print("Skipping Codex status line (config.toml changed during install)")
                return
            os.replace(tmp.name, path)
        finally:
            Path(tmp.name).unlink(missing_ok=True)
    print(f"Set Codex TUI defaults in {path}")


try:
    configure(Path(sys.argv[1]), sys.argv[2] == "1")
except (UnicodeError, tomllib.TOMLDecodeError, TypeError) as error:
    print(f"Skipping Codex status line (unsupported config: {type(error).__name__})")
