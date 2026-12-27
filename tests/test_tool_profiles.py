"""CAVI_BLENDER_TOOLS=core publishes a smaller catalog through the real stdio server."""

import asyncio
import json
import os
import sys
import tempfile
import unittest

from mcp import Client, StdioServerParameters

from cavi_blender_mcp.server import CORE_TOOLS


def catalog(**environment):
    async def listed():
        with tempfile.TemporaryDirectory() as folder:
            parameters = StdioServerParameters(
                command=sys.executable, args=["-m", "cavi_blender_mcp.server"],
                env={**os.environ, "CAVI_BLENDER_WORKSPACE": folder,
                     "CAVI_BLENDER_CONNECTION": os.path.join(folder, "connection.json"), **environment})
            async with Client(parameters) as client:
                return (await client.list_tools()).tools

    return asyncio.run(listed())


def size(tools):
    return len(json.dumps([tool.model_dump(mode="json", exclude_none=True) for tool in tools]))


class ToolProfileTests(unittest.TestCase):
    def test_the_core_profile_publishes_only_core_tools_at_two_thirds_of_the_catalog(self):
        full, core = catalog(), catalog(CAVI_BLENDER_TOOLS="core")
        self.assertEqual(len(full), 20)
        self.assertEqual({tool.name for tool in core}, CORE_TOOLS)
        self.assertLess(size(core), size(full) * 2 / 3)

    def test_an_unknown_profile_stops_the_server(self):
        with self.assertRaises(Exception):  # noqa: B017 - the server exits before the handshake.
            catalog(CAVI_BLENDER_TOOLS="tiny")
