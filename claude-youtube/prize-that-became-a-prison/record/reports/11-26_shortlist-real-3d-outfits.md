# Shortlist real 3D outfits

*Helper report, 2026-11-26 07:13 UTC*

I've got a shortlist for all five characters, but none of the free sources has a usable women's trench coat, so that one item costs about $5. Everything else can come from the free MakeHuman/MPFB clothing library, which is my recommended source for cohesion.

**Why MakeHuman/MPFB:** all its clothes are made for the same adult base mesh, the low-poly meshes are cheap to render on a CPU, and the MPFB add-on in Blender skin-weights them to the rig it builds. That fit is direct only if the mannequin is an MPFB body. If it isn't, put an MPFB body with matching proportions underneath, fit the clothes to it, then shrink-wrap the clothes onto the mannequin and copy its skin weights. MakeHuman garments come as .mhclo/.obj and their pages give no polygon counts.

### 1. Woman travelling, 2014
| Name | URL | Source | Licence | Price | Formats | Polys | Rig | Type | Fit risk |
|---|---|---|---|---|---|---|---|---|---|
| Female Trench Coat (Marvelous Designer), Derek Elkins | artstation.com/marketplace/p/pAoL/female-trench-coat-marvelous-designer | ArtStation | Standard Use | $5 | MD, OBJ | n/s | no | garment | High-poly simulation mesh: reduce and refit |
| Womens Trench Coats MD+OBJ | cgtrader.com/3d-models/character/clothing/womens-trench-coats-marvelous-designer-project-and-obj | CGTrader | price and licence type not seen | ? | MD, OBJ | "high poly" | no | garment, A-pose | Heavy mesh, needs reducing |
| toigo_ankle_boots_female / toigo_flats | static.makehumancommunity.org/assets/assetpacks/shoes01.html | MakeHuman | CC0 | free | mhclo/obj | n/s | MPFB | garment | Low |
| punkduck_lace_up_blouse or janexx_old_female_sweater; punkduck_handbag01 | …/shirts02.html; …/equipment03.html | MakeHuman | CC-BY | free | mhclo/obj | n/s | MPFB | garment | Low |

For trousers I'd use the Toigo female suit trousers (CC0, suits01 pack), but I didn't check what they look like.

### 2. Customs/security officers
| Name | URL | Source | Licence | Price | Formats | Polys | Rig | Type | Fit risk |
|---|---|---|---|---|---|---|---|---|---|
| punkduck uniform jacket, trousers and peaked cap (train driver) | makehumancommunity.org/content/train_conductor.html | MakeHuman | cap: CC-BY (seen); jacket and trousers: probably CC-BY | free | mhclo/obj | n/s | MPFB | garment | Low; recolour it dark and paint out any badges |
| Police Officer Uniform – Marvelous Designer | cgtrader.com/3d-models/character/clothing/police-officer-uniform-marvelous-designer | CGTrader | Royalty Free (no AI) | not captured | OBJ, MD | high-poly, triangles, no clean-up | no | garment, A-pose | Heavy; insignia not checked |
| elvs_emt_uniform_jacket/pants_male | …/assetpacks/suits03.html | MakeHuman | CC-BY | free | mhclo/obj | n/s | MPFB | garment | Ambulance uniform, may have patches; no cap |

### 3. Suited man and older man
| Name | URL | Source | Licence | Price | Formats | Polys | Rig | Type | Fit risk |
|---|---|---|---|---|---|---|---|---|---|
| toigo_male_suit_tie_and_jacket / toigo_male_suit_3 | …/assetpacks/suits01.html | MakeHuman | CC0 | free | mhclo/obj | n/s | MPFB | garment | Low |
| male_elegantsuit01 | …/makehuman_system_assets.html | MakeHuman | CC0 | free | mhclo/obj | n/s | MPFB | garment | Low |
| mindfront_cardigan_long_open_front + elvs_male_shirt_untucked_bd1 | …/assetpacks/shirts02.html | MakeHuman | CC-BY | free | mhclo/obj | n/s | MPFB | garment | Low |
| "Buisness man", Poly_Phan | sketchfab.com/3d-models/fa412fe174ac48a88c1a15f03ee646f0 | Sketchfab | CC-BY | free (login) | Sketchfab | 9,982 | no | full character | The suit would have to be cut away from the body |

### 4. Woman's prison uniform
| Name | URL | Source | Licence | Price | Formats | Polys | Rig | Type | Fit risk |
|---|---|---|---|---|---|---|---|---|---|
| elvs_male_coveralls_1 | makehumancommunity.org/node/2698 | MakeHuman | CC-BY | free | mhclo/obj | n/s | MPFB | garment | Medium: a men's garment on a female body, so the chest may poke through; recolour |
| Prisoner Female – Rigged | cgtrader.com/3d-models/character/woman/prisoner-female-rigged-[id] | CGTrader | Royalty Free (no AI) | $14.99 | OBJ, glTF | n/s | yes | full character | Not known if the uniform separates from the body |
| Prisoner Jumpsuit – Realistic Outfit | cgtrader.com/3d-models/character/clothing/prisoner-jumpsuit-realistic-outfit | CGTrader | Royalty Free (no AI) | not captured | FBX | "low poly" | n/s | garment | Has black stripes, so not plain |

### 5. Judge's robe
| Name | URL | Source | Licence | Price | Formats | Polys | Rig | Type | Fit risk |
|---|---|---|---|---|---|---|---|---|---|
| LOWPOLY Judge Robe Costume | cgtrader.com/3d-models/character/clothing/lowpoly-judge-robe-costume | CGTrader | Royalty Free (no AI) | $3.50 | FBX, OBJ, 4K textures | 5,119 | n/s | garment (for the standard male MetaHuman body) | Low-medium: shrink-wrap it onto the mannequin |
| Graduation Gown 2020, mika-anim | sketchfab.com/3d-models/ce854349069c4535bf41c813eea3e991 | Sketchfab | CC-BY | free (login) | Sketchfab | 1,575 | no | garment | Pose and scale not checked |
| maciekg_wizard_robe | makehumancommunity.org/clothes/wizard_robe.html | MakeHuman | CC-BY | free | mhclo/obj | n/s | MPFB | garment | Hood and trim not checked; recolour black |

### Top picks
1. **Woman:** the ArtStation trench coat ($5), with MakeHuman trousers, boots or flats, blouse and handbag. It's the only real coat I found that isn't AI-made and allows commercial use.
2. **Officers:** punkduck's train-driver uniform, because it's the only option with a real peaked cap, it's in the same library, and it's light to render.
3. **Suit:** Toigo's suit (CC0). **Older man:** Mindfront's cardigan, Elvaerwyn's shirt, and trousers from the CC0 system set.
4. **Prison:** Elvaerwyn's coveralls, recoloured. It's free and in the same library; for a plain top and trousers instead, use the CC0 system clothes.
5. **Judge:** the CGTrader robe ($3.50), at 5k polygons and the most realistic. The wizard robe is a free fallback from the same library.

### What the author needs to do
- **MakeHuman packs:** free zip downloads from the asset-pack pages, with no login shown. Load them with MPFB2 in Blender. CC0 items need no credit.
- **CC-BY items need a credit line in the YouTube description**, for example: "Clothing from the MakeHuman Community asset repository: uniform jacket, trousers and cap and handbag01 by punkduck; long open-front cardigan by Mindfront; shirt and coveralls by Elvaerwyn; [wizard robe by MaciekG]. Licensed CC BY." Credit mika-anim the same way if the Sketchfab gown is used.
- **Sketchfab:** a free account is needed to download.
- **CGTrader and ArtStation:** paid, with an account. These "Royalty Free" and "Standard" licences allow monetised video; none of my picks has an editorial-only licence.

### Rejected
- **"Trench Coat Elegance"** on Sketchfab: AI-made (Meshy) full figure.
- **"Jensen Trench Coat":** male, 235k faces, and probably fan art of a game character.
- **Sketchfab police results:** all SWAT or tactical gear.
- **"Apocalypse: Geared Survivor":** CC-BY-NC, so not allowed in a monetised video.

### Could not verify
- Licence and price for the CGTrader women's trench coat; price of the police uniform and jumpsuit; who made the CGTrader items.
- Whether the Mindfront cardigan, Elvaerwyn's shirt and coveralls, the train-driver uniform, the Toigo women's suit and the CC0 system set look right for these characters. I read only their names on the pack pages and didn't check pictures for logos or insignia.
- Licence of the train-driver jacket and trousers (the cap is CC-BY), and which CC-BY version MakeHuman means.
- What pose MakeHuman clothes are made in, and polygon counts for them.
- Rig state of most paid items.
- Fab listings.
- Quaternius and Kenney: not checked within the call budget. From what I already knew, both are stylised low-poly, so unlikely to suit realistic proportions.

One note on method: the Sketchfab search API (`api.sketchfab.com/v3/search`) can be read through `agent-reach read`, which gives licence and face counts, but replies are cut at 20,000 characters, so only about four results come back per call.
