# critique:checkin_hall#1

*Helper report, 2026-11-26 15:12 UTC*

## scores

**composition:** 5

**lighting:** 4

**materials:** 4

**set_dressing:** 4

**grounding_scale:** 5

**cast:** 4

**story_read:** 5

**technical:** 6

**pro_level:** False

## verdict

This is a clean, competent blockout of a check-in hall, but it isn't noir and it isn't at fern level yet. The biggest problem is that the brief's lit island never forms. A 24 x 12 m 'hall_bounce' area light fills everything to the same mid grey. In the profile and scale frames, Dawn, the agent, the counter and the bags all sit within about one stop of each other. In the wide, the five closed positions and the back wall are as readable as the open one, while the grade crushes 11% of the frame to pure black (ceiling, glazed end wall). So the frames are flat in the middle and dead at the edges, the opposite of deep but readable shadows. The practicals the beat depends on don't work as light sources. The scale display, the one object Ch 04 is about, reads as a pale grey card with no spill on its post, the duffel or the plate. The agent's monitor puts no visible blue on his face. The camera grammar works in the wide and scale frames: the wide shows the hall, the open position and the queue lanes, and the scale close-up has a clear subject and good depth. The profile is busy and evenly lit, with two light fittings cut off at the top edge and a big flat conveyor guard filling the bottom right. The shoulder reverse is the weakest frame. Dawn looks screen-left, away from the agent, so the eyeline is wrong. About 40% of the frame is empty wall above her head. The agent shows only as a bright, bald-looking blurred head with no shoulder or suit. The night hall behind her is a flat panel grid with six identical round bokeh dots, so it reads as a studio backdrop, not a terminal. On materials: the weigh plate's streaky noise (stretch 14, cvar 0.2, bump) reads as wood grain or carpet in close-up. The steel corner guard of the counter shows a coarse smeared streak, which looks like a UV-stretch artefact. The laminate is flat with no wear. The Tripo trolley's handle is visibly lumpy at f/2.8 in the profile. On set dressing: the back wall is bare panels, the ceiling is a black void, and the belt's end housing ('coll_end') reads as a plain crate in the wide because its curtain mouth faces away from camera. There are no columns, bins or kiosks. On the cast: the statues read well, but Dawn's left hand hovers with splayed fingers instead of resting on the ledge, and her right hand brushes the display head. The agent looks down at his desk, not at the display. The shoes05 sneakers show diagonal side stripes that read like a sports brand's mark, which breaks the no-brands rule, and they look wrong with a skirt suit and dark socks. On the technical side, the renders are clean: no fireflies, no visible haze speckle, good AA. The faults are the crushed grade on the wide and the texture smear. Compared with koi-pond-keycap's macro, where every surface carries micro-detail and the light has direction, these frames look like a lit greybox.

## fixes

- **priority:** 1
  
  **camera:** all
  
  #### problem
  
  Flat fill kills the lit island and the noir contrast: hall_bounce (24x12 m, 20 W) puts everything at the same mid grey, and the closed positions read as well as the open one.
  
  #### fix
  
  In checkin_row(), cut hall_bounce to about 3 W and shrink it to 8x4 m, or delete it and replace it with a cool 'moonlight' area light (about 15 W, colour (0.5,0.62,0.85), 6x3 m) just outside the glazed end wall, aimed into the hall so it rims the stanchions and floor from the left. Darken the wall panels (m['wall'] rgb 0.07 -> 0.035) and the bulkhead (0.085 -> 0.05). Tighten pos0 down_front / down_agent spread from 110 to 55-65 degrees so they throw pools on the floor and counter. Raise down_front 600 -> 900 so Dawn and the scale sit about 2.5 stops above the closed counters. Target in the graded wide: the open position p99 about 200, closed counters below 40, back wall behind Dawn below 60.
- **priority:** 1
  
  **camera:** scale
  
  #### problem
  
  The scale display, the subject of the beat, reads as a pale grey card. It throws no glow and no spill, and the bezel is lit as brightly as the face.
  
  #### fix
  
  Raise disp_light from 0.8 W to about 8 W, spread 120, so it lights the top of the duffel, the post collar and the plate rim with a faint cyan. Keep the 'scale display' emission around 14-20, but darken the surroundings (see fix 1) and the plastic head (plastic_mid bezel rgb 0.12 -> 0.03) so the face is the brightest thing in the right third. Add a 1-2 mm emissive inner edge (strength 4) round the screen to suggest a backlight bleed. Check that the graded display face is about 1.5 stops above anything else in the frame, without clipping (below 245).
- **priority:** 1
  
  **camera:** shoulder
  
  #### problem
  
  The eyeline is wrong: Dawn looks screen-left, away from the agent in the right foreground. The agent's head is also the brightest large mass in frame, with no shoulder or suit, and there is 40% dead headroom.
  
  #### fix
  
  Change Dawn's pose to turn her head towards the agent: pose_figure 'head' (6, 10) -> about (4, -12), sign as needed so her nose points at the agent's eye. Check it by aiming at focus_agent. Move the camera to about (0.32, 1.7, 1.42) and the aim to (0.39, -0.3, 1.48) so her eyes sit on the upper third (y about 240 of 720), and the agent's suited shoulder and collar fill the bottom-right corner as a dark soft mass. Darken the foreground head: cut down_agent 240 -> 70 or add a shadow-casting flag above the agent so his head reads as a dark rim-lit silhouette at about 30% of Dawn's face value. Hide the bright white edge left of his head (the monitor body or tag printer at x 880-960) or move it out of frame.
- **priority:** 2
  
  **camera:** shoulder
  
  #### problem
  
  The background reads as a studio backdrop: a flat panel grid, one bar light and six identical, evenly spaced bokeh dots. There is no hall.
  
  #### fix
  
  Behind Dawn (camera looks towards -Y), put real depth in the lens: two or three chrome stanchion heads and belts at 2-4 m catching a specular kick, a column (m['column']) at about 6 m, and the fluorescent fittings in perspective. Replace the six apron dots with 15-25 emissive spheres at 15-60 m, radii 0.05-0.25, mixing the warm sodium (1.0,0.7,0.45) and cool white materials, so the bokeh varies in size and brightness. Keep the fluorescent bar soft but not centred; shift it 20% left.
- **priority:** 2
  
  **camera:** profile
  
  #### problem
  
  Dawn's left hand hovers with splayed fingers above the ledge instead of resting on it. Her right hand touches the display head. The agent looks at his desk, not the display. His face shows no monitor light.
  
  #### fix
  
  Retune l_arm from (46,4,44) until the palm lies flat on the ledge top at z = LEDGE+0.035, with the fingers together and the forearm angled down about 20 degrees; check contact with a ray cast or a 2 mm clearance print. Drop r_arm so it hangs at her side, or move Dawn 0.15 m along -X so it clears the display head by at least 5 cm. Agent: change the head turn so his gaze hits scale_display, roughly head (10, -20) instead of (16, 30); test the sign. Raise mon_light from 5 W to about 25 W and the monitor screen strength from 2.6 to 5, so his face and lapels carry a visible blue key with falloff.
- **priority:** 2
  
  **camera:** profile
  
  #### problem
  
  Framing is untidy. Two ceiling fittings are cut off at the top edge, and the conveyor side guard is a large flat grey slab in the bottom right.
  
  #### fix
  
  Tilt the aim down about 0.1 m (aim z 1.0 -> 0.9) or move the camera z to 1.35 so the fittings leave the frame or sit fully in it. Darken coll_guard / feed_guard in this view (steel -> steel_worn, rgb 0.3) or move the camera 0.3 m in -Y so the guard drops out of the bottom right.
- **priority:** 2
  
  **camera:** wide
  
  #### problem
  
  The grade crushes about 11% of the wide to pure black, so the glazed end wall and the apron, the frame's sense of night outside, vanish. The upper 30% is a black void ceiling.
  
  #### fix
  
  Raise m['night'] strength from 0.5 to 1.5 and add 10-15 more apron lamps at varied distances so the glazing mullions silhouette against them. Add the moonlight area light from fix 1. Give the ceiling structure: a grid of slim dark slats or coffers (box 0.05 x 6 m every 1.2 m, m['bulk'], bevel 0.004) so the fittings' bounce shows form. Or tilt the aim down (aim z 1.5 -> 1.15) to trade ceiling for floor reflections. Target graded black% below 3.
- **priority:** 3
  
  **camera:** scale
  
  #### problem
  
  Materials read as CG up close. The weigh plate's streaky noise reads as wood or carpet. The steel corner guard on the desk shows a coarse vertical smear. The laminate faces are flat, with no wear.
  
  #### fix
  
  Weigh plate: pbr stretch (1,14,14) -> (1,120,120), cvar 0.2 -> 0.05, bump 0.05 -> 0.008, roughness (0.25,0.4), aniso 0.6. Or make it diamond tread plate with a 25 mm bump pattern. Desk 'corner' guards: use m['steel_v'] (vertical brushing) instead of m['steel'], and drop the noise stretch so there is no smear. Add wear to laminate and laminate_dark: a roughness and value variation band 0-0.25 m (kick and scuff zone, value -15%, roughness +0.15) and soft edge darkening near the reveal. Add faint smudges on the dark ledge (roughness 0.16 -> 0.45 in noise patches at scale 3).
- **priority:** 3
  
  **camera:** profile
  
  #### problem
  
  The Tripo luggage trolley is lumpy, with a melted handle and a warped basket, and the profile shows it sharply enough to read.
  
  #### fix
  
  Either push it 1-1.5 m back along -X and further out of the f/2.8 focus plane, or build a Python trolley: 25 mm steel tube frame, a 0.55 x 0.9 m wire basket of 4 mm rods at 40 mm pitch, two 200 mm rear wheels and two 100 mm castors, and a bevelled handle bar with a dark rubber grip. That is about 2,000 triangles.
- **priority:** 3
  
  **camera:** wide
  
  #### problem
  
  Set dressing is thin and one prop reads as a placeholder. coll_end at the right looks like a plain crate, because its curtain mouth faces away from camera. The back wall is bare, and there are no columns or terminal furniture.
  
  #### fix
  
  Turn the curtain mouth towards the camera, or cut a belt opening with rubber flaps into the back wall behind each scale (0.9 x 0.5 m, flaps as in collector()). Add one or two clad columns (m['column'], 0.6 x 0.6 m, 3 m apart from the queue). Add a steel bin, an extinguisher cabinet (m['red'] exists) on the back wall, and a blank A-frame floor sign by the queue entry. Keep the total restrained, at about 4-6 extra objects.
- **priority:** 3
  
  **camera:** profile
  
  #### problem
  
  Dawn's shoes05 are sneakers with diagonal side stripes that read like a sports brand's mark, which breaks the no-brands rule. Sneakers and dark ankle socks also read wrong with the skirt suit.
  
  #### fix
  
  Swap shoes05 for a plain court-shoe or pump option from shoes01-06 with no side graphics, tinted (0.08,0.075,0.07). Or override the shoe material to one uniform dark leather with no texture. Make the dark sock band the same stone tone as her legs, or a sheer dark tights tint, so the leg reads continuous.
- **priority:** 4
  
  **camera:** wide
  
  #### problem
  
  Contact is weak. Dawn's feet and the trolley wheels have almost no contact darkening on the floor, so the figures sit lightly.
  
  #### fix
  
  After cutting the fill (fix 1), check the contact shadows again. If they are still weak, lower the floor's roughness variation so the reflections ground the figures, check the soles at z = 0 (no 1-2 cm gap from the MakeHuman shoe offset), and make sure the down_front pool casts a short shadow towards the camera.
