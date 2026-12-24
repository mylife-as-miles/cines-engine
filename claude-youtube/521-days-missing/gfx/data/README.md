# gfx/data

## Map data (map, map_continent, search_pins)

| file | used by | what it holds |
|---|---|---|
| `map_region.json` | `gfx/map.html` | Utah, Idaho, Oregon and their neighbours (state rings as shared arcs), lakes, rivers, a graticule, and the few places the narration names |
| `map_continent.json` | `gfx/map_continent.html` | North America: countries, state and province lines, the large lakes, a graticule, and Natural Earth's populated places as plain points |
| `map_detail.json` | `gfx/map.html` (close shots, zoom 3 and in) | close-range hydrography the region file leaves out: Natural Earth's 10 m North American river supplement and small lakes and reservoirs, eastern Oregon to [home lake]; built by `prep_map_detail.py` |
| `search_board.json` | `gfx/search_pins.html` | northern Utah and its neighbours for the searchers' wall map: states, counties ([home county] apart), lakes, rivers, [home town] |

**Source and licence.** Natural Earth vector data, version 5.2.0-pre GeoJSON from
https://github.com/nvkelso/natural-earth-vector (`geojson/<name>.geojson`). Natural Earth is in the public domain: no
permission or credit is needed (naturalearthdata.com, "Terms of use"; also noted in `archive/CATALOGUE.md`). Layers used:
`ne_10m_admin_1_states_provinces`, `ne_10m_admin_2_counties`, `ne_10m_lakes`, `ne_10m_lakes_north_america`,
`ne_10m_rivers_lake_centerlines`, `ne_10m_rivers_north_america` (detail only), `ne_10m_populated_places_simple`, `ne_50m_admin_0_countries`,
`ne_50m_admin_1_states_provinces_lines`. No roads layer is used.

**Town coordinates** Natural Earth lacks come from GNIS / Wikipedia values recorded in `archive/CATALOGUE.md` section 2
([home town] 41°56'47"N 111°23'37"W; Huntington 44°21'03"N 117°15'55"W). `map_region.json` also holds a point at Perry,
Utah (from the catalogue, approximate). `map.html` does not use it by default: the plain arc ends on the [home town] pin.
It is drawn, as an unnamed cold point, only when a shot's plan sets `PLAN.arc_end: "perry"`, which waits on the shot
plan's open question 7 (the author's). Nothing
else is placed: no roads, no route, no mileage.

**Projection.** Spherical Lambert conformal conic (R = 6371 km), pre-projected to kilometres with y pointing down; each
page only scales and translates (`map.html` adds its own tilt for 06-12).

**Rebuild.**

    <gfx python> tools/prep_map_data.py --raw <folder with the Natural Earth .geojson files> [--out gfx/data]

    <gfx python> -I gfx/data/prep_map_detail.py [--raw archive/media/maps]     # map_detail.json only

The scripts also look in `archive/media/maps/` (git-ignored) for the files. `prep_map_data.py`'s built-in `--raw` default is a session
scratch folder that will not exist later: pass `--raw`.

## Article cards (`articles.json`, used by `gfx/articles.html`)

Four cards written for the film. Each says in new words what one real article published before October 2026 said: the
same facts, the same date line, nothing added and no sentence copied, so a viewer cannot search a headline and land on a
page with her name (the author, 22 Dec 2026). The article behind each card is recorded with its outlet, date and title
words (a URL or title that holds a name is withheld). Names of the girl and her family and the town are tokens the page
draws as solid bars; nothing on screen names an outlet. The file's own note says what was left out.

Other files in this folder belong to other graphics and are described by their own pages.

## The land (gfx3)

`gfx3/geo_bake.py fetch` downloads elevation tiles (Terrarium format) from the open data set **Terrain Tiles on AWS**
(`s3.amazonaws.com/elevation-tiles-prod`, made by Mapzen, now looked after by the Linux Foundation; sources for this
region are USGS 3DEP and SRTM, both public domain; the set asks for credit: "Terrain Tiles, Mapzen"). `bake` resamples
them to the same projection as the maps above and gives the land its colours, which are ours, by height, slope and
region: they are not satellite pictures. Everything it writes goes to `out/gfx3/geo/`, outside git. Put the credit in
the video's description, not on screen.
