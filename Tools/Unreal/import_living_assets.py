"""Import Work assets into the full map without adding another simulation."""

import unreal

from editor_asset_import import fbx_options, import_asset
from import_visual import slot_name
from living_asset_source import SOURCE, read
from strancice_materials import save_asset
from visual_materials import Palette

DESTINATION = "/Game/Strancice/LivingAssets"
MATERIALS = {
    "Trim": ("#171e20", .54, .02, "Polymer"),
    "Tire": ("#232424", .76, 0, "Tire"),
    "Fabric": ("#3d4245", .69, 0, "Textile"),
    "FabricTrim": ("#656668", .72, 0, "Textile"),
    "Leather": ("#222526", .61, 0, "Polymer"),
}


class LivingAssets:
    def __init__(self):
        self.catalog = read(SOURCE / "catalog.json")
        textures = {group: {"files": {part: f"Materials/{group}_{part}.png"
                    for part in ("Color", "Roughness", "NormalGL")}}
                    for group in ("Clearcoat", "Polymer", "Textile", "Tire")}
        self.palette = Palette(SOURCE, textures, {slot: row[:3] for slot, row in MATERIALS.items()},
                               root=f"{DESTINATION}/Materials", mapped={slot: row[3] for slot, row in MATERIALS.items()})

    def material(self, slot, paint=None):
        if slot == "PaintBlue" and paint:
            # Use a distinct material slot key so the material graph preserves each authored tint.
            slot = f"FleetPaint_{paint[1:]}"
            self.palette.swatches[slot] = (paint, .265, .60)
            self.palette.mapping[slot] = "Clearcoat"
        return self.palette.material(slot) if slot in self.palette.swatches else None

    def static(self, path, group, paint=None):
        options = fbx_options(import_normals=True)
        options.set_editor_property("import_materials", True)
        mesh = import_asset(path, f"{DESTINATION}/{group}", path.stem, unreal.StaticMesh, options)
        for index, slot in enumerate(mesh.get_editor_property("static_materials")):
            material = self.material(slot_name(slot), paint)
            if material:
                mesh.set_material(index, material)
        save_asset(mesh)
        return mesh

    def traffic(self):
        meshes = []
        for row in self.catalog["vehicles"]:
            manifest = SOURCE / row["manifest"]
            data = read(manifest)
            mesh = self.static(manifest.parent / data["traffic_static"], f"Traffic/{row['id']}",
                               data["paint_srgb"][data["default_paint"]])
            meshes.append(mesh)
        return meshes

    def facades(self, actors, visual, buildings):
        path = SOURCE / self.catalog["architecture"]["manifest"]
        facade = read(path)
        for row in facade["overlays"]:
            anchor = buildings.get(row["ruian_id"])
            if anchor is None or any(abs(a - b) > .02 for a, b in zip(anchor, row["anchor_ue_cm"], strict=True)):
                raise RuntimeError(f"Facade {row['id']} does not match the Complete World anchor")
            mesh = self.static(path.parent / row["file"], "Architecture/Overlays")
            actor = visual.place_mesh(actors, f"V061_Facade_{row['id']}", mesh, anchor, tags=("V061_Facade",))
            actor.set_editor_property("is_spatially_loaded", True)
