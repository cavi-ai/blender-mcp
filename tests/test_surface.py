import asyncio
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import ANY, patch

from cavi_blender_mcp import server
from cavi_blender_mcp.client import OPERATIONS

TOOLS = {"scene_info", "scene_edit", "inspect_uv_layout", "inspect_mesh_quality", "inspect_rig", "compare_rig_motion", "inspect_skin_clearance", "rig_edit", "render_preview",
         "session_control", "object_edit", "mesh_edit", "assign_material", "bake",
         "asset_io", "review_sheet", "level_edit", "scatter", "geometry_nodes", "asset_library"}


class SurfaceTests(unittest.TestCase):
    def capture(self, result=None):
        calls = []

        def call(operation, params):
            calls.append((operation, params))
            return result if result is not None else {"path": "/tmp/x.png", "workspace": "/w"}

        patcher = patch.object(server, "BridgeClient", return_value=SimpleNamespace(call=call))
        patcher.start()
        self.addCleanup(patcher.stop)
        return calls

    def test_catalog_has_expected_tools(self):
        tools = asyncio.run(server.mcp.list_tools())
        self.assertEqual({tool.name for tool in tools}, TOOLS)

    def test_rig_inspection_is_read_only_and_bounded(self):
        self.assertIn("inspect_rig", OPERATIONS)
        calls = self.capture()
        asyncio.run(server.inspect_rig("Rig", ["Skin"], max_influences=4))
        self.assertEqual(calls, [("inspect_rig", {
            "armature": "Rig", "meshes": ["Skin"], "max_influences": 4,
            "action": None, "checks": [], "samples": 8})])

        async def invalid():
            return await server.mcp.call_tool("inspect_rig", {
                "armature": "Rig", "meshes": ["Skin"], "max_influences": 33})

        with self.assertRaisesRegex(Exception, "32"):
            asyncio.run(invalid())

    def test_motion_comparison_is_read_only_and_keeps_matching_options(self):
        from cavi_blender_mcp.operations import LEASE_FREE
        calls = self.capture()
        asyncio.run(server.compare_rig_motion("Rig", "Baked", [server.MotionSkinPair(
            source="Skin", candidate="BakedSkin")], 1, 25, .001,
            samples=32, vertex_match="point_set", candidate_frame_offset=1.))
        self.assertEqual(calls[0][0], "compare_rig_motion")
        self.assertEqual(calls[0][1]["candidate_frame_offset"], 1.)
        self.assertEqual(calls[0][1]["meshes"], [{"source": "Skin", "candidate": "BakedSkin"}])
        self.assertIn("compare_rig_motion", LEASE_FREE)
        tool = next(t for t in asyncio.run(server.mcp.list_tools()) if t.name == "compare_rig_motion")
        self.assertTrue(tool.annotations.read_only_hint)

    def test_uv_layout_is_read_only_and_requires_measurement_inputs(self):
        from cavi_blender_mcp.operations import LEASE_FREE

        calls = self.capture()
        asyncio.run(server.inspect_uv_layout(["Prop"], (2048, 1024), 8.))
        self.assertEqual(calls, [("inspect_uv_layout", {
            "names": ["Prop"], "texture_resolution": (2048, 1024), "padding_pixels": 8.,
            "uv_layer": None, "comparison_budget": None, "material": None})])
        self.assertIn("inspect_uv_layout", LEASE_FREE)
        tool = next(t for t in asyncio.run(server.mcp.list_tools())
                    if t.name == "inspect_uv_layout")
        self.assertTrue(tool.annotations.read_only_hint)
        self.assertEqual(set(tool.input_schema['required']), {'names'})
        self.assertTrue({'texture_resolution','padding_pixels','udim_image'} <=
                        set(tool.input_schema['properties']))
        with self.assertRaisesRegex(ValueError, 'requires texture_resolution and padding_pixels'):
            asyncio.run(server.inspect_uv_layout(['Prop']))

    def test_scene_info_pages_or_targets_one_object(self):
        calls = self.capture()
        asyncio.run(server.scene_info(limit=5, offset=10))
        asyncio.run(server.scene_info(name="Cube"))
        self.assertEqual(calls, [("scene_info", {"limit": 5, "offset": 10}),
                                 ("object_info", {"name": "Cube"})])

    def test_scene_info_limit_is_bounded(self):
        async def invalid():
            return await server.mcp.call_tool("scene_info", {"limit": 1001})

        with self.assertRaisesRegex(Exception, "1000"):
            asyncio.run(invalid())

    def test_render_preview_needs_no_lease(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'x.png'
            path.write_bytes(b'\x89PNG\r\n\x1a\n')
            calls = self.capture({'path': str(path)})
            asyncio.run(server.render_preview("x.png", resolution=64, orthographic=True))
        operation, params = calls[0]
        self.assertEqual(operation, "render_preview")
        self.assertNotIn("lease_id", params)
        self.assertTrue(params["orthographic"])
        self.assertNotIn("settings", params)

    def test_preview_settings_are_forwarded_without_a_scene_edit_or_lease(self):
        from cavi_blender_mcp import scene_models
        self.assertTrue(hasattr(scene_models, "PreviewSettings"), "Temporary preview settings are missing")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "preview.png"
            path.write_bytes(b"\x89PNG\r\n\x1a\n")
            calls = self.capture({"path": str(path)})
            settings = scene_models.PreviewSettings(view_transform="Standard", exposure=1.25)
            asyncio.run(server.render_preview("x.png", renderer="eevee", settings=settings))
        operation, params = calls[0]
        self.assertEqual(operation, "render_preview")
        self.assertEqual(params["settings"], {"display_device": "sRGB", "view_transform": "Standard", "look": "None", "exposure": 1.25,
            "gamma": 1, "bit_depth": "16", "use_curve_mapping": False,
            "use_white_balance": False, "use_compositing": False})
        self.assertNotIn("lease_id", params)

    def test_preview_settings_reject_unknown_fields_and_invalid_numbers(self):
        from cavi_blender_mcp import scene_models
        self.assertTrue(hasattr(scene_models, "PreviewSettings"), "Temporary preview settings are missing")
        for values in ({"gamma": 0}, {"exposure": float("nan")}, {"bit_depth": "32"},
                       {"use_compositing": 1}, {"unexpected": True}):
            with self.subTest(values=values), self.assertRaises(ValueError):
                scene_models.PreviewSettings.model_validate(values)

    def test_actions_map_to_owned_bridge_operations(self):
        calls = self.capture()
        asyncio.run(server.object_edit("transform", "Cube", rotation_degrees=(0, 0, 90),
                                       lease_id="L"))
        asyncio.run(server.object_edit("set_color", "Cube", rgba=(1, 0, 0, 1), lease_id="L"))
        asyncio.run(server.mesh_edit("unwrap", "Cube", uv_layer="Lightmap", lease_id="L"))
        asyncio.run(server.asset_io("export", "a.glb", names=["Cube"], lease_id="L"))
        inner = [(params["operation"], params["params"]) for _, params in calls]
        self.assertTrue(all(operation == "owned_edit" for operation, _ in calls))
        self.assertEqual(inner[0][0], "transform_object")
        self.assertEqual(inner[1], ("set_color", {"lease_id": "L", "name": "Cube",
                                                  "rgba": (1, 0, 0, 1), "slot": 0}))
        self.assertEqual(inner[2][1]["angle_limit_degrees"], 66)
        self.assertIsNone(inner[2][1]["island_margin"])
        self.assertEqual((inner[2][1]["margin_px"], inner[2][1]["texture_resolution"]), (4, 1024))
        self.assertEqual(inner[3][0], "export_mesh")
        self.assertFalse(inner[3][1]["include_empties"])

    def test_action_parameters_are_checked_before_the_bridge(self):
        calls = self.capture()
        for coroutine, message in [
            (server.object_edit("create_primitive", "P"), "kind is required for action"),
            (server.object_edit("shade", "P", rgba=(1, 1, 1, 1)), "Not valid for action=\\w+:\\srgba"),
            (server.mesh_edit("modifier", "P", kind="bevel"), "amount is required for action"),
            (server.asset_io("save", "a.blend", names=["P"]), "Not valid for action=\\w+:\\snames"),
        ]:
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                asyncio.run(coroutine)
        self.assertEqual(calls, [])

    def test_generate_runs_without_lease(self):
        calls = self.capture()
        with (patch.dict("os.environ", {"CAVI_BLENDER_WORKSPACE": "/w"}),
              patch.object(server, "generate", return_value={"path": "g.glb"}) as generate):
            asyncio.run(server.asset_io("generate", "g.glb", image="in.png"))
        self.assertEqual(calls, [])
        generate.assert_called_once_with(Path("/w"), "in.png", "g.glb", None, None, None, None, None,
                                         cancel=ANY)
