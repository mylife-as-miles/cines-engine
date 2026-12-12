# SISYPHUS: FrameThrower references (film and animation libraries)

Pulled on 12 December 2026 with the FrameThrower connector. The film library was used for the live shots, 01–05 and
09–13. The animation library was used for the ink shots, 06–09. These are references for composition, light, timing
and acting. They are never inputs for generation.

No image credits were spent. `get_frame_image` was not called and no clips were asked for. The frames were looked at
only through the free preview tiles in the results. Those tiles were kept outside the repository and deleted afterwards.

The author's own reference is Marcell Jankovics's *Sisyphus* (1974), with the rule "adapt the grammar, not the
shots". It is not in the animation library. `get_animation_title "Sisyphus"` found no title. A story-brief search for a
wordless black-ink short about a man pushing a stone up a mountain returned only Sayonara, Zetsubou-Sensei. Nothing
below stands in for it.

## What the libraries hold

**Film library**

| Title | Result |
| --- | --- |
| The Naked Island (Kaneto Shindô, 1960) | **Not in.** The director filter finds only Onibaba and Kuroneko ([grid](https://framethrower.ai/search?adv=%7B%22director%22%3A%22Kaneto%20Shind%C3%B4%22%7D)). A search by name returns Onibaba first ([grid](https://framethrower.ai/search?q=The%20Naked%20Island%20(1960)%20Kaneto%20Shindo%2C%20woman%20carrying%20water%20buckets%20on%20a%20yoke%20up%20a%20steep%20bare%20island%20slope)). Without the accent, "Kaneto Shindo" finds nothing. |
| The Turin Horse (Béla Tarr, 2011) | **Not found.** A Tarr filter for 2011 gives 0. A windstorm search returns other films ([grid](https://framethrower.ai/search?q=black%20and%20white%2C%20an%20old%20man%20and%20his%20daughter%20walking%20into%20a%20violent%20windstorm%20on%20a%20bare%20hill%2C%20a%20lone%20tree)). Tarr's Damnation and Family Nest are in ([grid](https://framethrower.ai/search?adv=%7B%22setting%22%3A%22exterior%22%2C%22director%22%3A%22B%C3%A9la%20Tarr%22%7D)). |
| Fitzcarraldo (Werner Herzog, 1982) | **Not found.** A Herzog filter for 1982 gives 0. The steamship search returns other films ([grid](https://framethrower.ai/search?q=a%20steamship%20hauled%20up%20a%20muddy%20jungle%20hillside%20by%20ropes%20and%20men)). Aguirre is in. |
| Valhalla Rising, Andrei Rublev, Stalker (1979), The Seventh Seal, Gerry, The Revenant, Dune: Part Two | In. |
| The Red Turtle (Michael Dudok de Wit, 2016) | In the **film** library, tagged as stylised CG. It is not in the animation library. |

The craft filters can miss films that are there. A Bergman filter for 1957 gave 0, but a text search found The Seventh
Seal; its director field ends in a comma. So a filter result of 0 was always checked with a text search.

**Animation library**

| Title | Result |
| --- | --- |
| The Tale of the Princess Kaguya (Isao Takahata, Studio Ghibli, 2013) | In; 219 shots indexed. https://framethrower.ai/animation/the-tale-of-the-princess-kaguya-2013 |
| Feeling from Mountain and Water (Te Wei, Shanghai Animation Film Studio, 1988) | In. The library lists the director as "Wei Te". It is wordless ink wash. https://framethrower.ai/animation/feeling-from-mountain-and-water-1988 |
| Mushishi | In, under the name "Mushi-Shi (2005)". The spelling "Mushishi" finds nothing. https://framethrower.ai/animation/mushi-shi-2005 |
| Mind Game (Masaaki Yuasa, Studio 4°C, 2004) | In; the results were weak (see below). https://framethrower.ai/animation/mind-game-2004 |
| Devilman Crybaby (Masaaki Yuasa, Science SARU, 2018) | In; the results were weak (see below). https://framethrower.ai/animation/devilman-crybaby-2018 |
| Inu-Oh | **Not in.** It reports "No animation title called 'Inu-Oh'". The Science SARU listing has eight titles and this is not one of them. |
| Ping Pong the Animation | **Not in.** It reports no title of that name. A search by look returned other titles ([grid](https://framethrower.ai/animation?q=table%20tennis%20player%20close-up%2C%20sweat%2C%20sketchy%20loose%20lines%2C%20intense%20eyes)). |
| Wolfwalkers | **Not in.** It reports no title of that name, and the Cartoon Saloon studio filter gives 0. |
| The Red Turtle | **Not in** the animation library ([grid](https://framethrower.ai/animation?q=a%20man%20shipwrecked%20alone%20on%20an%20island%20beach%2C%20a%20giant%20red%20turtle%2C%20quiet%20wordless%2C%20ink%20line%20drawing)). See the film library above. |
| Jankovics, Sisyphus (1974) | **Not in.** |

## Kaguya: how the line breaks down in the flight

The source is `get_animation_sequence` on clip 0593, the moonlit road. The search that found it
([View all](https://framethrower.ai/animation/the-tale-of-the-princess-kaguya-2013)) asked for the flight where the
drawing breaks into charcoal.

The index is sparse. It skips 94 s before 0584, and inside the run there are gaps of up to 12 s. So this is the shape of
the passage, not every drawing. Shots marked "caption" were read from the library's caption only. The others were looked
at.

| Clip | Time | What the drawing does | View |
| --- | --- | --- | --- |
| 0584, 0585 | 51:52–51:54 | Hands gather broken plates. Finished line and flat colour; the calm before the break (caption). | [view](https://framethrower.ai/animation/the-tale-of-the-princess-kaguya-2013?clip=0584) |
| 0587 | 51:55 | Close on her face. Hair and robe smear into rough, open strokes against pale blue. **The line starts to go.** | [view](https://framethrower.ai/animation/the-tale-of-the-princess-kaguya-2013?clip=0587) |
| 0588, 0589 | 51:56–51:57 | Cutaways: white cloth across a dark room, a woman in bed by a candle. The line is held and finished again (caption). | [view](https://framethrower.ai/animation/the-tale-of-the-princess-kaguya-2013?clip=0589) |
| 0591 | 52:03 | She bursts through the gate. The body is raw grey charcoal, the robes fly, red streaks. **The line is fully broken.** | [view](https://framethrower.ai/animation/the-tale-of-the-princess-kaguya-2013?clip=0591) |
| 0592 | 52:05 | Cloth flowing on dark (caption). | [view](https://framethrower.ai/animation/the-tale-of-the-princess-kaguya-2013?clip=0592) |
| 0593 | 52:07 | A one-point walled road, centred under a huge white moon. A trail of shed clothes, and the figure tiny. **Drawn calm and almost still: the scale beat.** | [view](https://framethrower.ai/animation/the-tale-of-the-princess-kaguya-2013?clip=0593) |
| 0594 | 52:19 | Her face, nearly frontal. The hair flies in heavy black strokes and the eyes go to the lens. **The face drawn hard.** | [view](https://framethrower.ai/animation/the-tale-of-the-princess-kaguya-2013?clip=0594) |
| 0595 | 52:22 | A field of rough charcoal grass strokes, a small red figure running, mountains. **The world itself turns to strokes.** | [view](https://framethrower.ai/animation/the-tale-of-the-princess-kaguya-2013?clip=0595) |

After this the sequence jumps to 54:54, which is another scene.

What it teaches for 06–08:
- The break is not one long dissolve. Raw strokes come in bursts (0587, 0591, 0594). Between them are shots where the
  line is held (0588, 0589). That is our "held under load, released in bursts".
- The scale beat (0593) is drawn calm and centred between two bursts. The figure is tiny.
- The order is close smear, then the body in raw strokes, then tiny in a vast frame, then the face drawn hard, then a
  wide field of strokes.

Not taken: the colour (red, blue, magenta wash), the moon and the night, and her running towards the lens. We are black
ink on white only.

## Per shot

Each search's full grid opens from its link. Frame links are the per-frame View links as the tools return them. The
composition named for each live shot comes from the lists in `research.md`. Where `SHOTS.md` already names one, it is
the same.

| Shot | Pick (title, director, year) | What it lends | View | Search | Composition | Not taken |
| --- | --- | --- | --- | --- | --- | --- |
| 01 clay ball to stone | 500 Days of Summer (Marc Webb, 2009) | One small brown object alone, centred, in a pale, empty frame. | [view](https://framethrower.ai/#frame/72899694-74e9-84f2-541a-44f2495bae22) | [View all](https://framethrower.ai/search?q=a%20small%20round%20clay%20ball%20on%20a%20plain%20pale%20surface%2C%20centred%2C%20still%20life%2C%20soft%20light) | Centre | The object itself and its pool of light. Our light is flat. The supplied clay image is the real first frame. |
| 01 | Stalker (Tyler Savage, 2020; not Tarkovsky's) | A small red sphere low on grey ground, with the lens near the ground: the ball as a thing in a landscape. | [view](https://framethrower.ai/#frame/bc46c7b6-7b68-369d-75dd-5bd00fb69b28) | same | Centre | Its darkness. |
| 02 foot of the slope, hands set | The Prowler (Joseph Losey, 1951) | A huge grey gravel hill rises as a pyramid. One tiny man crawls at its foot. This is the slope seen from its foot, with the man small at the base. | [view](https://framethrower.ai/#frame/7439e098-ff64-944e-7beb-1f21dd70dece) | [View all](https://framethrower.ai/search?q=a%20man%20pushing%20a%20heavy%20load%20uphill%2C%20straining%2C%20barren%20slope) | Negative Space | Black and white, and the crawl. The two searches for hands on a stone were weak: [hands](https://framethrower.ai/search?q=hands%20pressed%20flat%20against%20a%20large%20rough%20stone%2C%20low%20angle%2C%20about%20to%20push), [low angle](https://framethrower.ai/search?q=low%20angle%20at%20ground%20level%2C%20a%20man%20leaning%20his%20shoulder%20and%20hands%20into%20a%20huge%20rock%2C%20straining%20to%20move%20it). StillsLab's Valhalla Rising 16 and 17 serve the hands better. |
| 03 profile wide, small man, big mountain | The Red Turtle (Michael Dudok de Wit, 2016) | A huge smooth grey hill fills the lower frame. One tiny figure stands on the crest under a flat sky. It shows the size relation we want. | [view](https://framethrower.ai/#frame/fe4167b2-13f8-ca7d-0797-42aac71d4814) | [View all](https://framethrower.ai/search?q=lone%20small%20figure%20in%20profile%20on%20a%20barren%20grey%20mountain%20slope%2C%20overcast%20flat%20light%2C%20huge%20empty%20landscape) | The Diagonal | The green-grey tint. It is stylised CG, not live action. |
| 03 | The Last Temptation of Christ (Martin Scorsese, 1988) | A rocky slope runs as one diagonal across the frame. A tiny robed figure is on its top edge against a pale sky: the slope as one line. | [view](https://framethrower.ai/#frame/afe03d83-1539-411a-98ae-f06f53f85ec9) | same | The Diagonal | The red-brown ground; ours is ash-grey. |
| 03 | Out of Darkness (Andrew Cumming, 2024) | A huge dark peak, one tiny figure at its base, overcast. The mountain outweighs the man. | [view](https://framethrower.ai/#frame/7b966df8-c167-d9e1-78af-409242ab4615) | same | The Diagonal | Its teal tint (no teal-orange). |
| 04 foot slips, recovers | The Prowler (Joseph Losey, 1951) | A man scrabbles up a steep diagonal of loose gravel, glancing back. The body works against ground that gives way. | [view](https://framethrower.ai/#frame/130e254a-6f6c-d556-4768-ba4272f99724) | [View all](https://framethrower.ai/search?q=a%20man%20pushing%20a%20heavy%20load%20uphill%2C%20straining%2C%20barren%20slope) | Rule of Thirds, at ground level | Black-and-white noir, his shoes and clothes. |
| 04 | Il Bidone (Federico Fellini, 1955) | Grey gravel and dust move under a body on a slope. (The caption says only "barren gravel slope"; the picture shows a man tumbling.) | [view](https://framethrower.ai/#frame/9eb00a94-b1e9-301e-c541-2d5c7086db2b) | same | Rule of Thirds | The fall of the whole body; ours is one foot. The search for bare feet slipping was weak ([View all](https://framethrower.ai/search?q=bare%20feet%20slipping%20on%20loose%20rock%20and%20gravel%2C%20close-up)). |
| 05 close on the face, push into the eye | Deep Red (Dario Argento, 1975) | A bead of sweat at the temple and the eye, at long-lens distance. | [view](https://framethrower.ai/#frame/0e696349-5d8a-dd5a-0f29-08db55b436fc) | [View all](https://framethrower.ai/search?q=extreme%20close-up%20of%20a%20man's%20eye%2C%20sweat%2C%20strain%2C%20holding%20breath) | Rule of Thirds (ends on the eye at the left-third power point) | The grade and the darkness. |
| 05 | Man with a Movie Camera (Dziga Vertov, 1929) | One eye filling the frame in black and white. This is how far the push goes before the cut to ink. | [view](https://framethrower.ai/#frame/70ced47f-c6fd-6b2c-0ba7-45fd0c9af113) | same | Rule of Thirds | The centred eye; ours ends on the left third. |
| 05 | A Better Tomorrow (John Woo, 1986) | Sweat running into the eye under strain. | [view](https://framethrower.ai/#frame/1803b383-b0e0-274f-75a9-de7834d85a03) | same | Rule of Thirds | The dark night grade. The search for a profile face under overcast sky gave mostly night interiors ([View all](https://framethrower.ai/search?q=close-up%20profile%20of%20a%20bearded%20man's%20face%2C%20exhausted%2C%20sweat%2C%20outdoors%20under%20flat%20grey%20overcast%20sky)). StillsLab's The Lighthouse 109 is the better face against a flat sky. |
| 06 match cut into ink: the eye drawn | Towa no Quon 3: The Complicity of Dreams (2011), clip 0599 | An eye built from a few heavy black lash and lid strokes. It shows the same eye, drawn. | [view](https://framethrower.ai/animation/towa-no-quon-03?clip=0599) | [View all](https://framethrower.ai/animation?q=extreme%20close-up%20of%20a%20single%20eye%20drawn%20in%20rough%20black%20ink%20lines%20on%20white) | (ink) | The grey wash; ours is black on white. The Golden Kamuy eye in the same grid is brown and woody, and was not taken. |
| 06 | The Tale of the Princess Kaguya (Isao Takahata, 2013), clip 0594 | A face drawn hard at the peak: heavy black hair strokes, the eyes held. | [view](https://framethrower.ai/animation/the-tale-of-the-princess-kaguya-2013?clip=0594) | [View all](https://framethrower.ai/animation/the-tale-of-the-princess-kaguya-2013) | (ink) | Colour, and the stare into the lens. |
| 07 subjective scale in ink | The Tale of the Princess Kaguya, clip 0593 | The scale beat drawn calm between bursts. The figure is tiny and centred in a vast frame. | [view](https://framethrower.ai/animation/the-tale-of-the-princess-kaguya-2013?clip=0593) | [View all](https://framethrower.ai/animation/the-tale-of-the-princess-kaguya-2013) | (ink) | The moon, the night, the colour. |
| 07 | Feeling from Mountain and Water (Te Wei, 1988), clip 0091 | A tiny white figure on an ink-wash ridge in mist. The man becomes one mark against a brush mountain. | [view](https://framethrower.ai/animation/feeling-from-mountain-and-water-1988?clip=0091) | [View all](https://framethrower.ai/animation/feeling-from-mountain-and-water-1988) | (ink) | The soft grey wash and the mist. |
| 07 | Mushi-Shi (2005), ep 26, clip 2183 | A figure with a stick on a dark ridge at lower left, under a vast white-grey mist. Most of the frame is empty. | [view](https://framethrower.ai/animation/mushi-shi-2005?clip=2183) | [View all](https://framethrower.ai/animation/mushi-shi-2005) | (ink) | It is painted, not inked, in muted colour. |
| 08 abstract ink | Feeling from Mountain and Water, clip 0100 | A white textured mass held as negative space between black strokes. **This is the boulder as white inside black.** | [view](https://framethrower.ai/animation/feeling-from-mountain-and-water-1988?clip=0100) | [View all](https://framethrower.ai/animation?q=black%20ink%20brush%20strokes%20on%20white%20paper%2C%20a%20figure%20drawn%20in%20a%20few%20heavy%20sumi-e%20strokes%2C%20empty%20white%20space) | (ink) | The grey wash tones. |
| 08 | Feeling from Mountain and Water, clip 0098 | A tiny figure on top of one horizontal black brushstroke mass, floating in pale space. Man and ground are reduced to two marks. | [view](https://framethrower.ai/animation/feeling-from-mountain-and-water-1988?clip=0098) | same | (ink) | The horizontal; our slope rises lower left to upper right. |
| 08 | Feeling from Mountain and Water, clip 0102 | Horizontal ink smears with no subject left: the far end of the reduction. | [view](https://framethrower.ai/animation/feeling-from-mountain-and-water-1988?clip=0102) | [View all](https://framethrower.ai/animation/feeling-from-mountain-and-water-1988) | (ink) | The wash; ours keeps weighted strokes. |
| 09 the fall (ink side) | Genius Party Beyond (2008), clip 0091 | A huge dark sphere rolls down a rocky slope while people flee. It shows the weight of a round stone on a slope, in drawing. | [view](https://framethrower.ai/animation/genius-party-beyond-2008?clip=0091) | [View all](https://framethrower.ai/animation?q=a%20huge%20boulder%20rolling%20down%20a%20mountainside%2C%20dust%2C%20speed%20lines) | (ink) | The painterly colour and the crowd. The other results were cel boulders (Cyborg 009) and were weak. |
| 09 the impact (live side) | Il Bidone (Federico Fellini, 1955) | Grey gravel and dust thrown up on a slope by something heavy landing. | [view](https://framethrower.ai/#frame/9eb00a94-b1e9-301e-c541-2d5c7086db2b) | [View all](https://framethrower.ai/search?q=a%20man%20pushing%20a%20heavy%20load%20uphill%2C%20straining%2C%20barren%20slope) | The Diagonal, reversed | The man; ours is the stone alone. Both boulder searches were weak, returning vehicles and explosions ([dust](https://framethrower.ai/search?q=a%20large%20boulder%20rolling%20and%20tumbling%20down%20a%20rocky%20slope%2C%20dust), [hillside](https://framethrower.ai/search?q=a%20rock%20rolls%20down%20a%20steep%20hillside%2C%20small%20stones%20bouncing%20after%20it%2C%20wide)). |
| 10 upper slope, stillness | Gerry (Gus Van Sant, 2002) | A man stands still after effort, arms hanging, barren hills, a low thick grey cloud. | [view](https://framethrower.ai/#frame/127b177b-89f0-8009-fa30-153fac892b53) | [View all](https://framethrower.ai/search?adv=%7B%22setting%22%3A%22exterior%22%2C%22director%22%3A%22Gus%20Van%20Sant%22%2C%22year%22%3A%7B%22min%22%3A2002%2C%22max%22%3A2003%7D%7D) | Negative Space | His blue shirt, and facing the camera. |
| 10 | Images (Robert Altman, 1972) | A dark hill as one diagonal silhouette, with a tiny figure at the summit under a pale sky. | [view](https://framethrower.ai/#frame/090ba7c7-0098-bbea-b6c6-9047162cedf9) | [View all](https://framethrower.ai/search?q=lone%20small%20figure%20in%20profile%20on%20a%20barren%20grey%20mountain%20slope%2C%20overcast%20flat%20light%2C%20huge%20empty%20landscape) | Negative Space | The silhouette exposure; our man stays lit by flat daylight. |
| 10 | Valhalla Rising (Nicolas Winding Refn, 2009) | Grey volcanic rock under overcast sky, with a figure at the left edge. The ground and the light are close to ours. | [view](https://framethrower.ai/#frame/f7b57796-8003-ed75-b848-66d8d009bccf) | same | Negative Space | Nothing much: this is the nearest ground. |
| 11 the walk back, right to left; the palm | Far from the Madding Crowd (Thomas Vinterberg, 2015) | One small man on a frosted hill under a grey sky, low in the frame. | [view](https://framethrower.ai/#frame/c8cf21f5-293e-87a9-bba4-252226cca185) | [View all](https://framethrower.ai/search?q=a%20man%20walking%20down%20a%20barren%20hillside%20away%20from%20camera%2C%20back%20to%20camera%2C%20wide%2C%20overcast) | Negative Space (horizon high, at two-thirds) | The frost and the green. |
| 11 | The Last Temptation of Christ (Martin Scorsese, 1988) | A tiny figure on a vast plain under heavy grey overcast. | [view](https://framethrower.ai/#frame/47fc06a5-5f5a-0472-424e-7c964dca502b) | same | Negative Space | The flat plain; ours walks down a slope. |
| 11 | Passengers (Morten Tyldum, 2016) | A man bent, looking into his cupped palm. Only the gesture is taken. | [view](https://framethrower.ai/#frame/2f8f9759-7b1c-b438-412c-16aa6299f01e) | [View all](https://framethrower.ai/search?q=a%20man%20looking%20down%20at%20his%20own%20open%20palm%2C%20rough%20calloused%20hand%2C%20close) | (gesture only) | The interior, the light, the costume. |
| 12 feet set in the grooves | Duck, You Sucker (Sergio Leone, 1971) | Bare feet on dusty ground among footprints, at foot height. | [view](https://framethrower.ai/#frame/5af50364-8d56-bc2d-7a16-8b1ed5ef918b) | [View all](https://framethrower.ai/search?q=bare%20feet%20stepping%20into%20worn%20footprints%20in%20grey%20dirt%2C%20close%2C%20overhead) | Leading Lines | The warm, sunlit ground. |
| 13 the opening framing again | The Prowler (Joseph Losey, 1951) | The man small at the base of the great hill again, as in 02. | [view](https://framethrower.ai/#frame/7439e098-ff64-944e-7beb-1f21dd70dece) | [View all](https://framethrower.ai/search?q=a%20man%20pushing%20a%20heavy%20load%20uphill%2C%20straining%2C%20barren%20slope) | Parallels (01's Centre frame, matched) | As in 02. The real reference for 13 is our own 01. |

## Seen and not picked

- Dune: Part Two (Denis Villeneuve, 2024) [09be5d0c](https://framethrower.ai/#frame/09be5d0c-b1f6-6b71-3f75-c6088ba79f5c):
  a roped figure on a steep ridge in a dust storm. The diagonal is useful; the orange is not taken.
  [006d5f39](https://framethrower.ai/#frame/006d5f39-b8f1-b703-e5e4-1b706d59d98a) shows a figure crossing a huge dune.
  [Villeneuve grid](https://framethrower.ai/search?adv=%7B%22shot_size%22%3A%22wide%22%2C%22setting%22%3A%22exterior%22%2C%22time_of_day%22%3A%22day%22%2C%22director%22%3A%22Denis%20Villeneuve%22%2C%22year%22%3A%7B%22min%22%3A2021%2C%22max%22%3A2024%7D%7D);
  [dune-ridge search](https://framethrower.ai/search?q=tiny%20lone%20figure%20walking%20along%20the%20ridge%20of%20a%20huge%20sand%20dune%20in%20profile%2C%20vast%20empty%20frame%2C%20pale%20overcast).
- The Seventh Seal (Ingmar Bergman, 1957)
  [bd8d1cfb](https://framethrower.ai/#frame/bd8d1cfb-68a3-d102-19b3-dd25d42b84a4): the dance of death as silhouettes on
  a low ridge under a big sky
  ([View all](https://framethrower.ai/search?q=silhouettes%20of%20figures%20in%20a%20line%20dancing%20along%20the%20crest%20of%20a%20hill%20against%20a%20pale%20sky%2C%20black%20and%20white)).
  A live frame that already reads as black marks on white, for the look of 08.
- Andrei Rublev (Andrei Tarkovsky, 1966)
  [1a13e791](https://framethrower.ai/#frame/1a13e791-e16d-93a1-ee2f-8afdfb555ad4): black-and-white figures on a dark
  earth bank, with soil streaking down white snow like brush strokes
  ([Tarkovsky grid](https://framethrower.ai/search?adv=%7B%22shot_size%22%3A%22wide%22%2C%22setting%22%3A%22exterior%22%2C%22director%22%3A%22Andrei%20Tarkovsky%22%7D)).
  Also a live frame that reads as ink. Stalker (1979) in the same grid is green meadow, so nothing was taken from it.
- Valhalla Rising [967cf0c4](https://framethrower.ai/#frame/967cf0c4-edb5-78fe-dd2e-bb6973d9eb28): a figure walking up
  a fog-covered hill
  ([Refn grid](https://framethrower.ai/search?adv=%7B%22setting%22%3A%22exterior%22%2C%22director%22%3A%22Nicolas%20Winding%20Refn%22%2C%22year%22%3A%7B%22min%22%3A2009%2C%22max%22%3A2009%7D%7D)).
- Gerry [20d8c5bf](https://framethrower.ai/#frame/20d8c5bf-5ec7-9afa-11ba-2a8341c46ea5): two figures on a slope at
  dusk. Weak.
- Wedding Daze (2006) [ba4ffd68](https://framethrower.ai/#frame/ba4ffd68-f023-d968-9b37-246e2fe330f6): a man walking
  down a rocky slope, eyes on the ground. This is the body language for 11, and only that.
- The Revenant (Alejandro González Iñárritu, 2015): the craft frames here were weak
  ([grid](https://framethrower.ai/search?adv=%7B%22setting%22%3A%22exterior%22%2C%22director%22%3A%22Alejandro%20Gonz%C3%A1lez%20I%C3%B1%C3%A1rritu%22%2C%22year%22%3A%7B%22min%22%3A2015%2C%22max%22%3A2015%7D%7D)).
  StillsLab's gallery serves it better.
- Mind Game, clip 0738: a small figure running across a dark slope under a red sky. It is weak, and not our colour
  ([View all](https://framethrower.ai/animation/mind-game-2004)).
- Devilman Crybaby, ep 7 clip 0744: a runner leaning forward against a flat blue ground. This is the lean only
  ([View all](https://framethrower.ai/animation/devilman-crybaby-2018)).
- Straining silhouette under a weight: the search was weak
  ([View all](https://framethrower.ai/animation?q=a%20dark%20silhouette%20of%20a%20man%20bent%20forward%20straining%20to%20push%20a%20huge%20round%20weight%2C%20side%20view)).
  The nearest is Attack on Titan, movie 2, clip 0080, a man lifting a massive object from behind
  ([view](https://framethrower.ai/animation/attack-on-titan-movie-02-jiyuu-no-tsubasa?clip=0080)).
- Scale in black and white: the search returned mostly coloured anime
  ([View all](https://framethrower.ai/animation?q=a%20tiny%20figure%20at%20the%20foot%20of%20an%20enormous%20steep%20slope%20that%20fills%20the%20frame%2C%20the%20figure%20dwarfed%2C%20black%20and%20white)).
  The nearest is Mushi-Shi 0254, a small figure on a snowy hill.
- Sayonara, Zetsubou-Sensei, clip 0059: a black disc on white. This is a graphic option for the stone in 08, and weak
  ([view](https://framethrower.ai/animation/sayonara-zetsubou-sensei-2007?clip=0059)).
