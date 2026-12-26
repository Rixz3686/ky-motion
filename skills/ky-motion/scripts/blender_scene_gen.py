"""KY Motion — Blender 5.x compatible starter scene generator & reusable 3D builders."""
import json
import math
import os
import sys
import bpy
from mathutils import Vector


def args_after_dashes():
    return sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []


def srgb_channel_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_to_linear_rgb(hex_color: str) -> tuple:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))
    return (
        srgb_channel_to_linear(r),
        srgb_channel_to_linear(g),
        srgb_channel_to_linear(b),
    )


def make_mat(name: str, hex_color: str, roughness: float = 0.82, alpha: float = 1.0, emission: float = 0.0):
    rgb = hex_to_linear_rgb(hex_color)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*rgb, alpha)
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
        if "Alpha" in bsdf.inputs:
            bsdf.inputs["Alpha"].default_value = alpha
        if emission > 0.0 and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (*rgb, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emission
    return m


def add_cube(name: str, loc: tuple, dims: tuple, material, bevel: float = 0.04):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(material)
    if bevel > 0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        obj.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL")
    return obj


def add_cylinder(name: str, loc: tuple, radius: float, depth: float, material, rot=(0.0, 0.0, 0.0), verts=16):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(material)
    return obj


def add_peg_character(name: str, loc: tuple, shirt_hex: str = "#F7C948", skin_hex: str = "#F5E6D3", pants_hex: str = "#2B3A4A"):
    """Create a stylized egg/bean peg-person with spherical head, pill torso, and stick limbs."""
    x, y, z = loc
    skin_m = make_mat(f"{name}_skin", skin_hex, roughness=0.75)
    shirt_m = make_mat(f"{name}_shirt", shirt_hex, roughness=0.78)
    pants_m = make_mat(f"{name}_pants", pants_hex, roughness=0.82)
    ink_m = make_mat(f"{name}_ink", "#181818", roughness=0.6)

    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = (x, y, z)

    # Torso
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.34, location=(x, y, z + 0.72))
    torso = bpy.context.object
    torso.name = f"{name}_torso"
    torso.scale = (1.0, 0.85, 1.35)
    torso.data.materials.append(shirt_m)
    torso.parent = root
    torso.matrix_parent_inverse = root.matrix_world.inverted()

    # Head
    bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=14, radius=0.32, location=(x, y, z + 1.42))
    head = bpy.context.object
    head.name = f"{name}_head"
    head.data.materials.append(skin_m)
    head.parent = root
    head.matrix_parent_inverse = root.matrix_world.inverted()

    # Eyes (facing -Y)
    for side, ex in [("L", -0.10), ("R", 0.10)]:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=8, radius=0.04, location=(x + ex, y - 0.30, z + 1.45))
        eye = bpy.context.object
        eye.name = f"{name}_eye_{side}"
        eye.data.materials.append(ink_m)
        eye.parent = root
        eye.matrix_parent_inverse = root.matrix_world.inverted()

    # Legs
    for side, lx in [("L", -0.13), ("R", 0.13)]:
        leg = add_cylinder(f"{name}_leg_{side}", (x + lx, y, z + 0.22), 0.055, 0.44, pants_m, verts=10)
        leg.parent = root
        leg.matrix_parent_inverse = root.matrix_world.inverted()

    return root


def configure_render(cfg: dict, out_dir: str):
    scene = bpy.context.scene
    w, h, fps = int(cfg.get("width", 1080)), int(cfg.get("height", 1920)), int(cfg.get("fps", 30))
    if bpy.app.version >= (5, 0, 0) or bpy.app.version < (4, 0, 0):
        scene.render.engine = "BLENDER_EEVEE"
    else:
        scene.render.engine = "BLENDER_EEVEE_NEXT"

    scene.render.resolution_x = w
    scene.render.resolution_y = h
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.color_depth = "8"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "Standard"
    if hasattr(scene, "eevee"):
        scene.eevee.taa_render_samples = int(cfg.get("samples", 16))
    os.makedirs(out_dir, exist_ok=True)
    return scene, w, h, fps


def build_demo_scene(cfg: dict):
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)

    out_dir = os.path.abspath(cfg.get("blender_frames_dir", "work/blender"))
    scene, _, _, fps = configure_render(cfg, out_dir)
    duration = float(cfg.get("duration_seconds", 4.0))
    total_frames = max(2, int(round(duration * fps)))
    mode = cfg.get("mode", "story-drama")

    # Materials
    grass = make_mat("Grass", "#B8D89A")
    wall = make_mat("Wall", "#D8C6A6")
    roof = make_mat("Roof", "#E86A38")
    road = make_mat("Road", "#7D8287")
    dark = make_mat("WindowDark", "#1E2D45")
    trunk = make_mat("Trunk", "#5C3A21")
    leaf = make_mat("Leaf", "#3E7A42")

    # Base diorama
    add_cube("GrassBase", (0, 0, 0), (8.2, 7.2, 0.25), grass, 0.12)
    add_cube("Road", (0, -2.35, 0.14), (8.2, 1.35, 0.06), road, 0.02)
    add_cube("HouseBody", (0, 0.25, 1.15), (3.2, 2.4, 2.0), wall, 0.06)

    verts = [
        (-1.8, -1.1, 2.15), (1.8, -1.1, 2.15), (0, -1.1, 3.25),
        (-1.8, 1.6, 2.15), (1.8, 1.6, 2.15), (0, 1.6, 3.25),
    ]
    faces = [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (0, 2, 5, 3), (1, 4, 5, 2)]
    mesh = bpy.data.meshes.new("GableRoofMesh")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(roof)
    roof_obj = bpy.data.objects.new("TerracottaRoof", mesh)
    bpy.context.collection.objects.link(roof_obj)

    for x in (-0.95, 0.95):
        add_cube(f"Window_{x}", (x, -0.96, 1.45), (0.62, 0.06, 0.72), dark, 0.025)
    add_cube("Door", (0, -0.97, 0.82), (0.62, 0.07, 1.25), roof, 0.025)

    for x, y in ((-2.65, 1.8), (2.7, 1.65), (-2.8, -0.5), (2.8, -0.3)):
        add_cylinder(f"Trunk_{x}", (x, y, 0.48), 0.12, 0.7, trunk, verts=8)
        for z_off, rad in ((1.0, 0.58), (1.45, 0.42)):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rad, location=(x, y, z_off))
            bpy.context.object.data.materials.append(leaf)

    hero = add_peg_character("Hero", (-1.1, -1.75, 0.17), shirt_hex="#F7C948")

    # World lighting
    world = bpy.data.worlds[0] if bpy.data.worlds else bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (*hex_to_linear_rgb("#EFEFEF"), 1.0)
        bg.inputs[1].default_value = 0.85

    bpy.ops.object.light_add(type="AREA", location=(1.5, -5.0, 9.5))
    light = bpy.context.object
    light.data.energy = 1600
    light.data.shape = "DISK"
    light.data.size = 7.0
    light.rotation_euler = (math.radians(26), 0, math.radians(-18))

    # Camera
    bpy.ops.object.camera_add(location=(6.5, -9.5, 7.2))
    cam = bpy.context.object
    cam.name = "KYMotionCamera"
    target = Vector((0, -0.2, 1.0))
    cam.data.type = "ORTHO" if mode == "explainer-cutaway" else "PERSP"
    cam.data.sensor_fit = "HORIZONTAL"
    cam.data.ortho_scale = 9.5
    cam.data.lens = 45
    scene.camera = cam

    # Procedural frame loop (Blender 5.x safe; avoids action.fcurves breakage)
    for f in range(1, total_frames + 1):
        p = (f - 1) / max(1, total_frames - 1)
        angle = -0.10 + 0.20 * (0.5 - 0.5 * math.cos(math.pi * p))
        cam.location = (
            6.5 * math.cos(angle) - (-9.5) * math.sin(angle),
            6.5 * math.sin(angle) + (-9.5) * math.cos(angle),
            7.2,
        )
        cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
        hero.location.z = 0.17 + 0.04 * abs(math.sin(p * math.pi * 6.0))
        scene.frame_set(f)
        scene.render.filepath = os.path.join(out_dir, f"frame_{f:05d}.png")
        bpy.ops.render.render(write_still=True)

    print(f"KY Motion rendered {total_frames} frames to {out_dir}")


if __name__ == "__main__":
    args = args_after_dashes()
    cfg_path = args[0] if args else "examples/demo-project.json"
    with open(cfg_path, "r", encoding="utf-8") as f:
        build_demo_scene(json.load(f))
