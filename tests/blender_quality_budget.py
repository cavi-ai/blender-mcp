"""Topology inspection at the triangle cap finishes well inside its bridge timeout."""

import random
import sys
import time
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cavi_blender_mcp import blender_bridge as bridge
from cavi_blender_mcp.blender_quality import MAX_TRIANGLES
from cavi_blender_mcp.client import operation_timeout

LIMIT = operation_timeout("inspect_mesh_quality", {}) / 2


def add(name, vertices, faces):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    item = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(item)
    return item


def grid(size, place):
    vertices = [place(x / size, y / size) for y in range(size + 1) for x in range(size + 1)]
    faces = [(y * (size + 1) + x, y * (size + 1) + x + 1, (y + 1) * (size + 1) + x + 1,
              (y + 1) * (size + 1) + x) for y in range(size) for x in range(size)]
    return vertices, faces


side = int((MAX_TRIANGLES // 4) ** 0.5)
flat, flat_faces = grid(side, lambda u, v: (u, v, 0.0))
# Offset by part of a cell so the wall crosses face interiors instead of sharing grid lines.
wall, wall_faces = grid(side, lambda u, v: (u + 0.3 / side, 0.5 + 0.5 / side, v - 0.5 + 0.25 / side))
offset = len(flat)
crossing = add("Crossing", flat + wall, flat_faces + [tuple(i + offset for i in f) for f in wall_faces])
rng = random.Random(7)
points = [(rng.random(), rng.random(), rng.random()) for _ in range(MAX_TRIANGLES // 4)]
triangles = {tuple(sorted(rng.sample(range(len(points)), 3))) for _ in range(MAX_TRIANGLES - 200)}
soup = add("Soup", points, sorted(triangles))
for item in (crossing, soup):
    started = time.monotonic()
    result = bridge.dispatch("inspect_mesh_quality", {"names": [item.name], "checks": ["topology"]})
    seconds = time.monotonic() - started
    topology = result["objects"][0]["checks"]["topology"]
    print(item.name, round(seconds, 2), "s", topology["self_intersecting_face_pairs"],
          topology["coincident_vertex_pairs"])
    assert seconds < LIMIT, f"{item.name} took {seconds:.1f} s; the bridge allows {LIMIT * 2:.0f} s"
print("quality budget ok")
