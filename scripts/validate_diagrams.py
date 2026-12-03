"""Validate editable diagrams.net SVG exports without external requests."""

# SPDX-License-Identifier: AGPL-3.0-or-later

import base64
import binascii
import sys
import urllib.parse
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path

MAX_BYTES = 20 * 1024 * 1024
SVG = "{http://www.w3.org/2000/svg}svg"


def parse_xml(data: bytes) -> ET.Element:
    if not data or len(data) > MAX_BYTES:
        raise ValueError("XML is empty or exceeds the size limit")
    if b"<!ENTITY" in data.upper():
        raise ValueError("XML entity declarations are not supported")
    return ET.fromstring(data)


def diagram_model(page: ET.Element) -> ET.Element:
    model = page.find("mxGraphModel")
    if model is not None:
        return model
    payload = (page.text or "").strip()
    if not payload:
        raise ValueError("diagram page has no editable model")
    decoder = zlib.decompressobj(-15)
    raw = decoder.decompress(base64.b64decode(payload, validate=True), MAX_BYTES + 1)
    if len(raw) > MAX_BYTES or not decoder.eof or decoder.unused_data:
        raise ValueError("invalid or oversized compressed model")
    return parse_xml(urllib.parse.unquote_to_bytes(raw))


def validate(path: Path) -> int:
    if path.stat().st_size > MAX_BYTES:
        raise ValueError("SVG exceeds the size limit")
    svg = parse_xml(path.read_bytes())
    if svg.tag != SVG:
        raise ValueError("expected an SVG document")
    content = svg.get("content", "")
    document = parse_xml(content.encode("utf-8"))
    pages = document.findall("diagram")
    if document.tag != "mxfile" or not pages:
        raise ValueError("expected embedded diagrams.net source and at least one page")
    for page in pages:
        model = diagram_model(page)
        if model.tag != "mxGraphModel" or model.find("root/mxCell") is None:
            raise ValueError("diagram page has no editable graph cells")
    return len(pages)


def main() -> int:
    files = sorted(Path(".").rglob("*.drawio.svg"))
    files = [path for path in files if ".git" not in path.parts]
    if not files:
        print("No editable Drawio SVG exports found", file=sys.stderr)
        return 1
    failed = False
    for path in files:
        try:
            print(f"{path}: {validate(path)} editable page(s)")
        except (OSError, ValueError, ET.ParseError, binascii.Error, zlib.error) as exc:
            print(f"{path}: {exc}", file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
