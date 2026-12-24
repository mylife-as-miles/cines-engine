import lake_town_light as F, lake_town_geo as G
F.film = lambda season, render, path, *a, exposure=-0.2, **k: render(path, *a, exposure=exposure, **k)
for li in G.LIGHTS:
    if li["ob"].name == "sun0": li["ob"].data.color = (0.74, 0.475, 0.27)
    elif li["group"] in ("sun", "porch"): li["power"] = 0.0
bpy.data.objects["second_sky"].hide_render = True
