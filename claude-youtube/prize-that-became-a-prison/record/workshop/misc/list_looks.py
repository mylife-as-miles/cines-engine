import bpy
sc = bpy.context.scene
sc.view_settings.view_transform = "AgX"
for n in ["AgX - Punchy", "AgX - High Contrast", "AgX - Medium High Contrast", "AgX - Base Contrast", "Punchy", "High Contrast", "Medium High Contrast", "Very High Contrast", "AgX - Very High Contrast"]:
    try:
        sc.view_settings.look = n; print("OK", n, "->", sc.view_settings.look)
    except Exception as e:
        print("NO", n, str(e)[:80])
