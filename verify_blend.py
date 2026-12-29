#!/usr/bin/env python3
"""Reopen acoustic_guitar_gt.blend and verify GT structure.
Run: blender -b acoustic_guitar_gt.blend --python verify_blend.py
"""
import bpy

print("BLENDER_VERSION", bpy.app.version_string)
print("OBJECT_COUNT", len(bpy.data.objects))
for col in bpy.data.collections:
    print("COLLECTION", col.name, len(col.objects))
for name in ("Body_SpruceTop", "Body_BackAndSides", "Frets_Array",
             "Fretboard", "Bridge", "String_1", "Cutter_Soundhole"):
    ob = bpy.data.objects.get(name)
    if ob is None:
        print("MISSING", name); continue
    mods = [(m.type, getattr(m, "count", "")) for m in ob.modifiers]
    print("OBJECT", name, "type", ob.type, "modifiers", mods,
          "dims_m", [round(d, 3) for d in ob.dimensions])
cutter = bpy.data.objects["Cutter_Soundhole"]
print("SOUNDHOLE_DIAMETER_M", round(cutter.dimensions.x, 3))
print("MATERIAL_COUNT", len(bpy.data.materials))
print("EXTERNAL_IMAGE_FILEPATHS", [i.name for i in bpy.data.images if i.filepath])
print("TEXT_BLOCKS", [t.name for t in bpy.data.texts])
