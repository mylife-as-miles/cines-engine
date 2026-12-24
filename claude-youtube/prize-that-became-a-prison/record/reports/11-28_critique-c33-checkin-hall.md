# critique:C33:checkin_hall

*Helper report, 2026-11-28 02:38 UTC*

## scores

**composition:** 7

**lighting:** 7

**materials:** 6

**set_dressing:** 6

**grounding_scale:** 7

**cast:** 6

**story_read:** 6

**technical:** 6

**pro_level:** False

## verdict

checkin_hall at 5d38cc3 is clearly better than r8. The scale plate is native 2880x1620 and its display is clean to composite onto. The wide's low-left super area is clean. The luggage now reads charcoal and black at the same values from every angle. The card is now an object you can see. Graded frames contain no red or maroon. Two of the four are near a fern-level insert (wide 7, scale 7+).

The stage still fails the bar on the shoulder, which is the shot that has to carry the cold open's payment:
- The image says "she hands over her card and passport", not "she pays a fee". The terminal is half hidden behind the agent's shoulder and its screen is not seen.
- Dawn's hairline is a hard groove that reads as a swim cap at 110 px face width.
- Her flat, hyper-extended, splayed hand is almost as bright as her face (p90 154 vs 158).
- 11.7% of the shoulder's pixels sit below 8/255, 91% of them in the agent mass. The top of his head (median 14.4) does not separate from the background (15.1).

Problems in the other frames:
- Wide: Dawn's bun is a pale disc at skin value on a bald-looking head. The agent's suit reads mid grey (73 graded vs his 148 face) next to Dawn's 34 jacket.
- Profile: the agent's face leads his hands only in median (107 vs 86). Its peak equals theirs (p95 167 vs 165).
- Resolution: the stage cuts between 1920, 2880 and 1280x720 plates. Profile and shoulder would be upscaled 1.5x beside native plates.
- Materials and dressing are still boxy against the reference bar: plain laminate counter boxes, an untextured ledge top, and unidentified counter-end slabs at the scale's left edge.

Mean 6.4 (6.38).

## answers

1) Does the opening payment read without narration? Only half.

- **What works:** the card now reads as a card. In the shoulder it is about 90x35 px, graded median 135 on a dark passport, with rounded corners and a laminate edge. The 6-8 px strip from r8 is fixed.
- **What doesn't:** nothing in the frame says payment.
  - desk0_payment terminal sits at frame right (x 740-800, y 545-590). The agent's shoulder covers half of it, because the shoulder render moves the agent +0.24 m in X.
  - Only a 3x4 grid of plain keys shows. The 'terminal glass' (screen_mat strength 1.2) is not seen glowing.
  - The card lies on the passport under a flat palm, 15+ cm from the terminal.
- **How it reads cold:** a viewer reads "she presents her card and passport at check-in", which is ID. They do not read "she pays an excess-baggage fee".
- **What it needs:** the terminal in clear view, turned toward Dawn with a lit blank screen, and the card at it (or in her fingers over it). The passport should be secondary or out of the frame.

2) Do the temple and far jaw hold in the shoulder angle? Yes, they hold.

- The stepped hair bands and the pale knob on the frame-right jaw are gone.
- The foreground head is a smooth dark mass. An ear and temple sliver reads at about x 915-940, and the jaw line falls cleanly into the collar.
- **What remains:**
  - The top of the head (median 14.4) does not separate from the window behind it (15.1). It is held only by its soft edge gradient.
  - 11.7% of the frame is below 8/255, 91% of it in the agent's right-third mass. That is heavier than the film's average after the grade fix.

3) Do the scale and wide cut cleanly, with their compositing areas intact? Yes.

- **Scale display:** native 2880x1620, matching scale.corners.json; all four display corners are in frame.
  - Graded interior (eroded mask): mean 188, std 5.6. The only variation is the vignette gradient, about 194 at left to 181 at right.
  - Raw: 230.6, std 1.3, no clipping.
  - The bezel ring is 27 and the display is the brightest thing in frame (frame p99.9 = 194). OVERWEIGHT will sit on a clean, uniform panel.
- **Wide super area:** type.html puts 2014 at 0.072W / 0.80H and CHINA below it, roughly x 120-400, y 780-975.
  - That box measures mean 22.5, std 4.1, max 38, so the floor is clean.
  - The nearest stanchion pole and base sit at about x 395-480, y 893-925, only 25-35 px right of the type's likely end. Do not move the queue any closer.
- **Continuity across the cut:** the duffel is in front, the case behind it, and the post and display on the right in both. The case is graded 36 in both. The jump in angle and size is large enough for a straight cut.
- **Caveat:** the wide is 1920 while profile and shoulder are 1280x720.

4) Does the profile luggage match the other angles? Yes, now it does.

| Angle | Case (graded median) | Duffel (graded median) |
| --- | --- | --- |
| Profile | side 37, front 16 | top 37, side 20 |
| Scale | 36 | 27 |
| Wide | 36 | 33 |

- All three read charcoal and black nylon. Hiding the +X 'scale bag edge' light in the profile fixed the grey case.
- The case side still carries a cool sheen (p95 68). That is acceptable.

5) Does the agent's face lead the typing hands? Barely.

- Face: median 107, p95 167, max 178. Hands: median 86, p95 165, max 175.
- The face wins in median by about 0.3 stop, but the peaks are equal.
- The pale fingers sit on a near-black keyboard, so their local contrast is higher. At a glance the eye goes to the hands as much as to the face.
- It needs about a further third to half a stop between face and fingers.

**Red check:** the graded frames have zero red or maroon pixels.
- In the raw frames only the window bokeh lights are warm: wide x 7-19, y 257-268; profile and shoulder background lights. Their R minus max(G, B) is 20 or less and the grade neutralises them.
- The 'extinguisher' material is now neutral 0.06.

## fixes

- **priority:** 1
  
  **camera:** shoulder
  
  #### problem
  
  The payment does not read: the terminal is half hidden by the agent's shoulder (shifted +0.24 m in render()), only its key grid shows, its screen is not seen, and the card lies on a passport under a flat palm, which reads as ID handover.
  
  #### fix
  
  In pose_cast(), after placing desk0_payment_card:
  - Move 'desk0_payment terminal' to card.location + fwd*0.13 + a perpendicular offset that puts it left of the shifted agent's silhouette. Check that with project(CAMERAS['shoulder'], p, 1280, 720): aim for x about 640-720, y > 520.
  - Set its rotation_euler.z so the keypad and glass face Dawn (atan2(-fwd.y, -fwd.x) + pi/2 on the box's local Y), tilted about 15 degrees toward her.
  - Raise 'terminal blank glass' strength from 1.2 to about 3.0, and add a 0.06x0.05 m area light of about 0.3 W in front of it, visible_camera False, so it glows on her fingertips.
  - Slide the card so its leading short edge is 1-2 cm from the terminal's near end.
  - Move the passport pieces 6-8 cm back under her palm, or hide them in the shoulder render, so the card and the glowing terminal are the subject.
- **priority:** 1
  
  **camera:** shoulder
  
  #### problem
  
  Dawn's sculpted hairline is a hard dark groove at 110 px face width; it reads as a swim-cap edge. In the wide the same hair at skin value makes her bun a pale disc on a bald head.
  
  #### fix
  
  In build(), after castkit.relax_sculpted_hair(d), find Dawn's hair mesh(es) (children of d whose name contains 'hair' or 'bun').
  - Give them their own stone material in this module, as was done for the eyes (castkit.stone('counter statue hair', (0.27, 0.27, 0.28), 0.78)), about 0.6 of the 0.42 skin value. Add a Noise Texture into Bump (scale about 400 stretched along the comb direction, strength 0.12) so it reads as combed hair mass, not a cap.
  - Add a 2-iteration Smooth Corrective or Laplacian smooth on the hair's boundary vertex group, or push the boundary loop 1.5 mm into the scalp, so the edge becomes a value change rather than a groove line.
  - Check the wide: the bun should read darker than the neck.
- **priority:** 2
  
  **camera:** shoulder
  
  #### problem
  
  Dawn's left hand is flat, hyper-extended (curl=-8) and evenly splayed, and nearly as bright as her face (hand p90 154 vs face p90 158), so it competes with her.
  
  #### fix
  
  In pose_cast():
  - Change rest_hand(d, ...) curl from -8 to +10. Reduce the spread by adding about -4 degrees of the abduction component on f_index and +4 on f_ring/f_pinky in dp['hands'] for her L hand (mirror the R entries), so the fingers close together over the card.
  - Lower the hand by about 1/2 stop: enlarge 'pos0_hand flag2' from 0.14x0.10 to 0.20x0.14 and drop it 3 cm.
  - Target: face p90 at least 1.25x hand p90 in the graded shoulder.
- **priority:** 2
  
  **camera:** profile
  
  #### problem
  
  The agent's face only ties his typing hands at the peak (face p95 167 vs hands 165). The white fingers on the black keyboard pull the eye.
  
  #### fix
  
  In build()'s render() profile branch:
  - Change the 'Keyboard net' transparent colour from 0.5 to 0.33. This cuts the island spill over the fingers by about 0.6 stop.
  - Raise desk0_mon_light energy from 6 to 7.5 only while profile is active, keeping profile_aim on (AGENT x-0.05, y-0.12, z 1.62).
  - Target: face median at least 1.4x hands median and face p95 at least 1.2x hands p95 on the graded frame.
- **priority:** 2
  
  **camera:** profile, shoulder
  
  #### problem
  
  Mixed native resolutions in one sequence: wide 1920x1080, scale 2880x1620, profile and shoulder 1280x720. The two cast close-ups would be upscaled 1.5x next to native plates and look soft at the cut.
  
  #### fix
  
  Add final_res=(1920, 1080) to CAMERAS['profile'] and CAMERAS['shoulder'] and re-render them through shoot.py at final spp. Compare face edge and the hairline at 100% after the change.
- **priority:** 3
  
  **camera:** wide
  
  #### problem
  
  The agent's suit reads mid grey (graded median 73, one stop under his 148 face) next to Dawn's 34 jacket. That breaks the rule that fabric sits about two stops under the stone skin and makes him look lit like a mannequin in a window.
  
  #### fix
  
  Light-link the bulkhead key away from his clothes. Make a collection of the agent's garment meshes (the a.children_recursive meshes that are not body, eyes or hair) and exclude them from pos0_island and pos0_down_agent via each light's light_linking.receiver_collection (link only Dawn, the ledge, the counter front and the props), or lower those two lights for the agent only. Target: suit median 40 or less in the graded wide while his face stays at 140 or more.
- **priority:** 3
  
  **camera:** shoulder
  
  #### problem
  
  The top of the agent's foreground head (median 14.4) merges with the window (15.1), and 11.7% of the frame is crushed below 8/255, 91% of it in his right-third mass. The over-the-shoulder holds by its edge gradient only.
  
  #### fix
  
  Add a narrow rim for the shoulder render only: an area light 0.3x0.1 m at about 2-4 W, colour COOL, behind and above the agent (about AGENT + (0.35, 0.45, 1.95), aimed at the crown and shoulder line), visible_camera False, enabled in render() only when name == 'shoulder'. Target: crown edge about 10 levels over the background and crushed pixels under 8%.
- **priority:** 4
  
  **camera:** scale
  
  #### problem
  
  At the left edge, counter-end fragments (dark ledge slabs and a floating shelf line at about x 0-450, y 120-450 in 2880 px) read as unidentified shapes. The suitcase handle top sits almost tangent to the belt rail behind it.
  
  #### fix
  
  Either pan the scale camera aim about 0.05 m to +X (aim x 1.46 to 1.51) so the counter end leaves the frame, or dress the end as a readable bevelled laminate return with an edge band. Raise the telescopic handle 4 cm, or lower the camera 3 cm, so the handle top clears the rail line by at least 30 px.
- **priority:** 4
  
  **camera:** wide, shoulder
  
  #### problem
  
  Counters, ledge top and scale body are plain boxes with uniform laminate. Against the reference bar they read as blockout, most visibly the empty ledge-top slab across the bottom of the shoulder.
  
  #### fix
  
  In desk():
  - Add 3 mm edge banding (a separate bevelled strip in a slightly lighter, glossier material) on the ledge top's front edge.
  - Add a scuffed kick-plate strip, 0.12 m high in steel_y, with a noise-driven roughness wear band on the counter front.
  - Give the ledge-top material a fine bump (noise scale about 600, strength 0.05) and a roughness gradient that is polished where hands rest (around DAWN x) and matt elsewhere.
