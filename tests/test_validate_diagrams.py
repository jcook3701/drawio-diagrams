"""Regression tests for the Drawio export validator."""

# SPDX-License-Identifier: AGPL-3.0-or-later

import base64
import tempfile
import unittest
import urllib.parse
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path

from scripts.validate_diagrams import SVG, validate

MODEL = '<mxGraphModel><root><mxCell id="0"/></root></mxGraphModel>'


class DiagramValidationTests(unittest.TestCase):
    def fixture(self, content):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / "example.drawio.svg"
        ET.ElementTree(ET.Element(SVG, {"content": content})).write(
            path, encoding="utf-8"
        )
        return path

    def test_editable_uncompressed(self):
        self.assertEqual(
            validate(self.fixture(f"<mxfile><diagram>{MODEL}</diagram></mxfile>")),
            1,
        )

    def test_editable_compressed(self):
        compressor = zlib.compressobj(wbits=-15)
        raw = urllib.parse.quote(MODEL, safe="").encode("ascii")
        payload = base64.b64encode(compressor.compress(raw) + compressor.flush()).decode()
        self.assertEqual(
            validate(self.fixture(f"<mxfile><diagram>{payload}</diagram></mxfile>")),
            1,
        )

    def test_empty_export(self):
        with self.assertRaises(ValueError):
            validate(self.fixture("<mxfile/>"))

    def test_invalid_compressed_payload(self):
        with self.assertRaises(ValueError):
            validate(self.fixture("<mxfile><diagram>bad!</diagram></mxfile>"))

    def test_non_editable_model(self):
        with self.assertRaises(ValueError):
            validate(self.fixture("<mxfile><diagram><mxGraphModel/></diagram></mxfile>"))

    def test_entity_declaration(self):
        with self.assertRaises(ValueError):
            validate(self.fixture('<!DOCTYPE mxfile [<!ENTITY x "text">]><mxfile/>'))


if __name__ == "__main__":
    unittest.main()
