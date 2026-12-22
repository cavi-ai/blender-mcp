"""The source-file and GLB byte ceiling is read from configuration."""

import json
import os
import struct
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from cavi_blender_mcp.importing import DEFAULT_MAX_BYTES, inspect_glb, max_bytes


def write_glb(path, document, binary=b"\x00" * 44):
    payload = json.dumps(document).encode()
    payload += b" " * (-len(payload) % 4)
    binary += b"\x00" * (-len(binary) % 4)
    chunks = struct.pack("<II", len(payload), 0x4E4F534A) + payload
    chunks += struct.pack("<II", len(binary), 0x004E4942) + binary
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + len(chunks)) + chunks)


def triangle():
    return {
        "asset": {"version": "2.0"}, "buffers": [{"byteLength": 44}],
        "bufferViews": [{"buffer": 0, "byteLength": 44}],
        "accessors": [
            {"bufferView": 0, "componentType": 5126, "count": 3, "type": "VEC3",
             "min": [0, 0, 0], "max": [1, 1, 0]},
        ],
        "meshes": [{"primitives": [{"attributes": {"POSITION": 0}}]}],
        "nodes": [{"mesh": 0}], "scenes": [{"nodes": [0]}], "scene": 0,
    }


class SourceMaxBytesTests(unittest.TestCase):
    def test_default_is_64_mib(self):
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop("CAVI_BLENDER_SOURCE_MAX_BYTES", None)
            self.assertEqual(max_bytes(), DEFAULT_MAX_BYTES)
            self.assertEqual(DEFAULT_MAX_BYTES, 64 * 1024 * 1024)

    def test_configured_value_is_used(self):
        with patch.dict(os.environ, {"CAVI_BLENDER_SOURCE_MAX_BYTES": "128"}):
            self.assertEqual(max_bytes(), 128)

    def test_invalid_values_are_refused(self):
        for value in ("0", "-1", "64.0", "1e6", "abc"):
            with self.subTest(value=value), patch.dict(
                os.environ, {"CAVI_BLENDER_SOURCE_MAX_BYTES": value}
            ), self.assertRaisesRegex(ValueError, "CAVI_BLENDER_SOURCE_MAX_BYTES"):
                max_bytes()

    def test_inspect_glb_uses_the_configured_ceiling(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            write_glb(root / "prop.glb", triangle())
            size = (root / "prop.glb").stat().st_size
            with (
                patch.dict(os.environ, {"CAVI_BLENDER_SOURCE_MAX_BYTES": str(size - 1)}),
                self.assertRaisesRegex(ValueError, f"at most {size - 1} bytes"),
            ):
                inspect_glb(root, "prop.glb")
            with patch.dict(os.environ, {"CAVI_BLENDER_SOURCE_MAX_BYTES": str(size)}):
                self.assertEqual(inspect_glb(root, "prop.glb")["bytes"], size)

    def test_file_ceiling_does_not_limit_expanded_accessors(self):
        document = triangle()
        document["bufferViews"] = [
            {"buffer": 0, "byteLength": 3},
            {"buffer": 0, "byteOffset": 4, "byteLength": 36},
        ]
        document["accessors"][0].update(count=300, sparse={
            "count": 3,
            "indices": {"bufferView": 0, "componentType": 5121},
            "values": {"bufferView": 1},
        })
        del document["accessors"][0]["bufferView"]
        binary = bytes((0, 1, 2, 0)) + struct.pack("<9f", 0, 0, 0, 1, 0, 0, 0, 1, 0) + bytes(4)
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            path = root / "sparse.glb"
            write_glb(path, document, binary)
            size = path.stat().st_size
            self.assertLess(size, 300 * 12)
            with patch.dict(os.environ, {"CAVI_BLENDER_SOURCE_MAX_BYTES": str(size)}):
                self.assertEqual(inspect_glb(root, path.name)["bytes"], size)
