"""Add a Unicode map for embedded Adobe-Japan1 fonts in a PDF copy."""

import base64
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def find_cmap():
    override = os.environ.get("CODEX_PDF_CMAP")
    if override:
        return Path(override)

    for prefix in ("/opt/homebrew", "/usr/local", "/usr"):
        candidate = Path(prefix) / "share/poppler/cMap/Adobe-Japan1/Adobe-Japan1-UCS2"
        if candidate.is_file():
            return candidate
    raise FileNotFoundError("Adobe-Japan1-UCS2 not found; set CODEX_PDF_CMAP")


def needs_unicode_map(font, objects):
    if (
        not isinstance(font, dict)
        or font.get("/Subtype") != "/Type0"
        or font.get("/Encoding") != "/Identity-H"
        or "/ToUnicode" in font
    ):
        return False

    descendants = font.get("/DescendantFonts", [])
    if len(descendants) != 1:
        return False

    descendant = objects.get(f"obj:{descendants[0]}", {}).get("value", {})
    cid_info = descendant.get("/CIDSystemInfo", {})
    return (
        cid_info.get("/Registry") == "u:Adobe"
        and cid_info.get("/Ordering") == "u:Japan1"
        and "/FontDescriptor" in descendant
    )


def make_preview(source):
    output = source.with_name(f"{source.stem}-codex-preview.pdf")
    document = json.loads(subprocess.check_output(["qpdf", "--json", str(source)]))
    header, objects = document["qpdf"]
    mapping_ref = f'{header["maxobjectid"] + 1} 0 R'
    updates = {}
    for key, obj in objects.items():
        font = obj.get("value")
        if needs_unicode_map(font, objects):
            updates[key] = {"value": {**font, "/ToUnicode": mapping_ref}}

    with tempfile.TemporaryDirectory(dir=output.parent) as temporary_dir:
        candidate = Path(temporary_dir) / "preview.pdf"
        if updates:
            cmap = base64.b64encode(find_cmap().read_bytes()).decode("ascii")
            updates[f"obj:{mapping_ref}"] = {"stream": {"dict": {}, "data": cmap}}
            patch = Path(temporary_dir) / "update.json"
            patch.write_text(json.dumps({"qpdf": [header, updates]}), encoding="utf-8")
            subprocess.run(
                ["qpdf", str(source), f"--update-from-json={patch}", str(candidate)],
                check=True,
            )
        else:
            shutil.copyfile(source, candidate)
        candidate.replace(output)
    print(f"Codex preview: {output}")


if __name__ == "__main__":
    source = Path(sys.argv[1])
    try:
        make_preview(source)
    except (OSError, subprocess.CalledProcessError, ValueError) as error:
        print(f"Codex preview could not be generated: {error}", file=sys.stderr)
        sys.exit(1)
