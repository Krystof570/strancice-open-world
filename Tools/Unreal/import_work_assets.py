"""Translate Work native material metadata into the shared material graphs."""

import re

import unreal

from import_life_assets import hex_color, life_glass
from import_visual import slot_name
from living_asset_source import SOURCE
from strancice_materials import save_asset
from visual_materials import GRAPH, PROP, REVISION, Palette, connect, finish, linear, node

DEST = "/Game/Strancice/LivingAssets"
LIGHTS = {"Headlight", "Taillight", "Amber", "Matrix", "LED_Interior", "Readout"}


class WorkMaterials:
    def __init__(self, rows, group):
        colors={key:(hex_color(row["color"]),row["roughness"],row["metallic"]) for key,row in rows.items()}
        if "PaintBlue" in colors:
            colors["BodyPaint"]=colors.pop("PaintBlue")
        textures={key:{"files":row["files"]} for key,row in rows.items()
                  if {"Color","Roughness"} <= row["files"].keys()}
        mapped={"BodyPaint" if key=="PaintBlue" else key:key for key in textures}
        self.palette=Palette(SOURCE,textures,colors,root=f"{DEST}/Materials/{group}",mapped=mapped)
        self.glass=None

    def assign(self, asset, *, skeletal=False):
        prop="materials" if skeletal else "static_materials"
        slots=list(asset.get_editor_property(prop))
        for index, slot in enumerate(slots):
            name=re.sub(r"[._]\d{3}$","",slot_name(slot))
            if name=="GlassDark":
                self.glass=self.glass or life_glass()
                mat=self.glass
            else:
                key="BodyPaint" if name=="PaintBlue" else name
                if key not in self.palette.swatches:
                    unreal.log_warning(f"{asset.get_name()}: keeping the FBX material for {name}")
                    continue
                mat=self.palette.material(key)
                revision=unreal.EditorAssetLibrary.get_metadata_tag(mat,REVISION)
                if name in LIGHTS and unreal.EditorAssetLibrary.get_metadata_tag(mat,"WorkEmissive")!=revision:
                    brightness=node(mat,unreal.MaterialExpressionScalarParameter,(-700,460),
                                    parameter_name="WorkLight",default_value=.55 if name not in ("Amber",) else .0)
                    tint=node(mat,unreal.MaterialExpressionConstant3Vector,(-500,460),
                              constant=linear(self.palette.swatches[key][0]))
                    result=node(mat,unreal.MaterialExpressionMultiply,(-280,460))
                    connect(tint,result,"A")
                    connect(brightness,result,"B")
                    finish(result,PROP.MP_EMISSIVE_COLOR)
                    GRAPH.recompile_material(mat)
                    unreal.EditorAssetLibrary.set_metadata_tag(mat,"WorkEmissive",revision)
                    save_asset(mat)
            if skeletal:
                slot.set_editor_property("material_interface",mat)
            else:
                asset.set_material(index,mat)
        if skeletal:
            asset.set_editor_property("materials",slots)
        save_asset(asset)
