# Mistakes, and the rule that came out of each

Both films, November and December 2026. Written by Claude about its own work and the helpers it ran. Read it before a
new production; add to it after one.

## Telling the author the truth

| What happened | Rule now |
| --- | --- |
| Clothes on the first figures did not fit, and Claude kept patching instead of saying early that the method could not work | When a method is not working after two tries, say so, say why, and offer another |
| "3D" camera moves were faked by warping flat stills, which stretched faces, and this was not said plainly at first | Name a shortcut as a shortcut before the author finds it |
| GPU cost estimates were confusing | One quote, one unit, before the work: what it buys and the most it can cost |
| The author had to keep asking whether things were done, and where the full video was | Report without being asked: what is done, what is left, when; send finished parts early |
| Music was delivered as a file the author could not open | Deliver formats that play on a phone |

## Doing what was asked

| What happened | Rule now |
| --- | --- |
| Most shots fell back to still pictures to save credits, when moving 3D was the reason for using Blender | Do not trade away the point of the job to save money; put the choice to the author |
| Photographs the author supplied went unused, and later real material was used without imagination | Go through everything sent and say what each piece is doing in the cut |
| Chess-like stone figures stood in for the idea of the game in the story | Make an original design that carries the same idea, and ask early for the author's own recording of a real game |
| The second film lacked things the first had: a title after the hook, sound wave and captions on real voices | Before delivering, compare the cut against the previous film's habits |

## Picture

| What happened | Rule now |
| --- | --- |
| Garments built for other bodies, with no cloth solver | Clothes made for the body, or sewing patterns and a solver |
| Clothes made by pushing the body's skin outward | Never. Real garments |
| A test character rendered bald because hair was switched off | Every character is shown with hair, eyebrows and lashes |
| A wrist left floating beside a ledge; bowed arms and splayed fingers in a last picture | Look at hands and arms enlarged, at the film's own framing |
| A hand insert with no forearm looked stuck on | An insert needs a believable body and reason; check it at the cut's zoom |
| A pose made for the floor, used on a bed, looked deformed | Make each pose for the furniture it sits on |
| A figure's pose was checked on an unclothed body | No character is ever rendered undressed: check poses from joint numbers or on the dressed figure |
| A glow in a window read as a house fire; an arrest van glowed like a toy | A fresh reviewer looks at every shot; small lights and pale paint get measured |
| A real private house stood where the narration says "the house" | A real building must never appear to be a place it may not be |
| Glossy, clean, floating graphics read as an advertisement | Real places, one visible light, a slow camera, small quiet type |
| Thumbnails made from preview frames looked bad | Thumbnails get their own high-resolution pictures |
| A street in England went out with grey number plates at the back of the cars; there they are yellow | Things that differ from country to country (number plates, sockets, road paint, door locks, uniforms) are checked against real photographs before a picture leaves |
| A new shot plan asked for camera moves of 2 to 3 %, half of the last film's, in straight lines; on a phone that is a still picture | Measure against the last film before the first picture is rendered: about 6 % closer and 3 degrees round the subject. Nothing important in the outer 7 % of a picture, and what a near thing hides must exist |
| Hair made of evenly spread strands shone in level bands and read as a wig | Hair comes in locks of different length, each with its own slow wave. Put the test beside a real photograph at the same angle before the expensive picture |
| A message from the record was shown as one bubble on a plain blue ground, its words arriving one by one; the author: "This don't look like a real chat interface" | A phone in the picture shows a whole screen: clock, signal, battery, the person at the top, the day, bubbles with tails and times, three dots, then the whole message at once, and the line to type in. Our own design, no brand, only words from the record (`never-fiction/gfx/chat/`) |
| The lamp's reflection lay over the head of the chat and bleached the clock and the name | A reflection on a lit glass stays beside what has to be read |
| A police jacket lay over a pullover, and the pullover came through in five places | What a closed jacket hides is deleted under it, before the cloth is draped |
| Silver bands stood three millimetres off the jacket and looked like padded tubes | Sewn-on tape is a strip of the jacket's own surface, less than a millimetre high |
| A wall lit by a television looked like grey fog with a cardboard coat on it | Light needs its source in the picture, or the dark edge of it; film past the back of the set |
| A cap on the encoder (`-maxrate 24M`) was too tight for moving film grain, which then beat twice a second in the finished clips | No cap on clips and masters, only a quality (crf 16); the grain's strength is measured frame by frame (weakest at least 0.85 of the strongest) |
| The phones of three people calling for help were to show lock screens, and the owner's phone "three pictures", a number that stands nowhere | What a screen shows follows the record like a spoken line: who calls, who writes, and no count or clock it doesn't give |
| A clip passed every measurement (length, brightness, grain) and had a second copy of its figure standing behind a curtain: the camera uncovered a part of the room that had been filled from the picture with the figure in it | Whatever a move uncovers is filled from a room rendered without the figure and without what stands in front; the last frame of the cut is always looked at enlarged, along every front edge. Measurements don't replace looking |
| The third film was built as one 3D room after another, and the real footage waited outside it. The author: "you're no longer creative on how you present the whole stuff" | The 3D rooms are one kind of picture among several. Before filming, write down the one graphic idea that carries the recordings, photographs and pages through the whole film, and look at the first two minutes as one sheet: if ten pictures in a row are the same kind, change the plan (`never-fiction/design/GRAPHICS.md`) |
| A recording laid on a tablet on a dark table looked lifeless | A recording lights the space around it: its card stands in front, large, and its colour falls on the ground |

## Pace and sound

| What happened | Rule now |
| --- | --- |
| Shots averaged 3.4 seconds under slow narration and felt rushed | Hold about 4 to 5 seconds; give chapters a breath |
| Title music came in before the title card and ended before it did | Time the music to the card |
| Chapter breaks dropped the sound so far that they seemed like holes | A pause keeps room sound and music up |
| A voice sped up by stretching no longer sounded like itself | Shorten pauses or use the voice model's speed setting |
| An equalisation step recovered earlier was missing from a new cut script | Carry the whole sound chain into each new script and compare by ear |
| Narrator takes are not identical from run to run, and a re-record overwrote split pieces | Keep approved takes; record into new names |

## The work itself

| What happened | Rule now |
| --- | --- |
| A restart stopped every helper mid-job | Commit source as it is written; make stages resumable |
| Working scripts lived only in the temporary folder until the author asked for everything | Scripts that build the film go in the production's folder from the start |
| Scripts pointed at temporary folders by default | Defaults are repository paths or settings |
| A rebuilt figure did not appear because light layers were cached | Delete caches after changing a model |
| The disk filled during final encodes | Delete segments and encoder logs; they can be made again |
| The start time of a borrowed footage excerpt was never written down | Record every excerpt's source and in-point as it is cut |
| The privacy check skipped two words of its list, because their lines lacked "kind =", and still said "0 hits" | A guard stops when it cannot read something. The tool now refuses such a line. And a check that finds nothing is tried once on a text that must fail |
| Jobs waited in line while a quarter of the processor stood idle | Watch the real load, not a fixed number of places; short jobs that draw nothing get a lane of their own |
| Free memory was counted against the machine, not against the lower limit all our commands share; then the file cache was counted as used, and good jobs were held back | Count against the shared limit, and count file cache as free |
| A render died "out of memory" with five gigabytes free: the script had set itself a limit of four | Look for a job's own limit before blaming the machine |
| The YouTube and reference sites could not be reached at first | Check network access at the start and ask for files |
| A usage limit stopped eight helpers and two review rounds within minutes, with renders still waiting in line | Few helpers at once, each with one short complete list; judge the first pictures yourself before paying for reviewers; write state to disk, not into a helper's memory |
| A real photograph stood in front of a sunny cream wall with leaf shadows, and five of five reviewers called it an advertisement | A photograph of a person who died gets a real, darker room, one plain light, and nothing decorative; her face is the brightest thing in it |
| A wristwatch was used to show the time; it read as another hour, and as a watch advert | Time is shown by the clock on a wall or by plain figures, and only where the record gives it |
| Dark corners were laid over the finished picture, so a lamp near the edge turned grey | Darken corners with the light of the scene; the print carries only a trace |
| The narrator was recorded speaking a judge's and two officers' words in the first person, because the stand-in lines were taken from the script with the real voices, not from the script of the cut | Every recording starts from the script the cut was made with (`out/edit/script_now.json`); a line that waits for a real voice has its own reported wording there. `--also`, which reads a real speaker's row aloud, is for tests only |
| On 1 January 2027 a quick look at a join loaded 255 full HD frames at once; the machine ran out of memory and ended a helper's render | A check of pictures or clips holds two frames at a time, never all of them (`tools/clip_check.py`) |
| The same ended render still wrote "exit 0" in its log, and would have been taken for done | A script says it is finished only after testing that the picture is there (`set -o pipefail`, then `test -s`) |
| The first ground test measured everything rightly and changed 0.3 of 255 | A before and after that shows no visible difference is reported as that, and not sent as an improvement |
| The opening's shots and a title stood behind long renders with the same rank, and the machine worked for later chapters first | What the author waits for gets rank 1, by itself; the line is read again whenever something new is promised |
| Four helpers put 24 jobs in line at once; a waiting job is stopped after two hours, so many died without having started | A helper queues only what can start within the hour, one job each while the line is long; the line is the lead's to order |
| A sheet of enlarged details looked clean, and the whole picture still had a pale patch on a bed and torn scraps at a door frame | Look at the details and at the whole picture, at the first, the middle and the last frame that the cut shows |
| An opening cut fell in the middle of a phrase | Compare every cut with the words; where a question is asked, the answer's picture arrives in the pause before it |
| A finished picture was full of white specks: the denoiser had run out of memory and given up without an error | `never-fiction/scenes/grain_raw.py` measures the grain of every final before it is graded, and `shoot.py` stops on a bad one; give large outdoor places more memory |
| A new check looked for a picture under one name while some places add the time of day to theirs, and a good render ended with an error | Try a new check on one picture of every place before it goes into the tool that all of them use |
| Walnut crumbs on a pale cloth came out dark red-brown, in a film about a murder | No small dark red-brown thing on a light ground in such a film, whatever it is meant to be; ask how a stranger would read it |
| A bowl of oranges smeared at the picture's edge near the end of a move: the cut-out layer in front was only as wide as the picture | Measure before the render how far every layer must reach past the border for its move, draw it that wide, and let the mover stop when a layer's own edge comes into the picture |
| A finished half of a render was lost: background jobs are cut off after a fixed time, and the time spent waiting in line counted | `tools/render_line.sh`: a job that has waited too long ends before it starts, says so, and keeps its place when it is handed in again; one picture per job |
| Three sharp little teeth in a trouser hem went to the author because they were taken for folds | For every figure look enlarged at the head, both hands, the hem, and both trouser ends from inside and outside, before it is sent |
| Headphones lying on a shelf, seen edge-on in the dark, looked like a knife or a pistol | Look at every dark shape at phone size and ask what a stranger would take it for; in a crime film nothing may look like a weapon unless it is meant and told |
| Paving slabs and bricks with soft shading looked puffed up like cushions | Hard building materials are flat with sharp joints; their life comes from uneven heights, chipped edges, damp and dirt, not from rounding every piece |
| A door key with a white rectangular tag, filmed from mat height, looked like a small knife with a white handle | Look down on small things so that their own shape shows (the key's round bow, its teeth); then look at the picture 480 pixels wide and name what you see without the story |
| Two fridge magnets out of focus became a dark red and a brown spot on a light surface | In a crime film no small dark red or brown thing lies on a light ground in any place, and that is checked out of focus too; give such things light, clear colours |
| A message appeared on a phone while the narrator was still asking the question it answers | Words on a screen appear when they are read, at the earliest in the pause before; the word times of the recorded line are measured before the shot is filmed, not after |
| A strip of light under a door was even and pure white and looked like a neon tube | A gap of light is uneven: brighter in one place, broken by the brush or the floor, and it lights the first centimetres in front of it |
| Falling snow was drawn into the still picture, so some flakes would have hung in the air while others fell | Whatever moves in the shot must not be in the still layer behind it; compare the first and the last picture enlarged |
| Two big pictures started into the same free memory, both grew to 5 GB a minute later, and the machine ended both of them | The line counts what running jobs will still need (`LINE_PEAK` in `tools/render_line.sh`), not only what is free at this moment |
| A shot that moved in on a real person's photograph lost the photograph's lower edge near its end; it was approved because only the first picture and the middle were looked at closely | A photograph of a real person stays whole from the first to the very last picture: measure the four corners of the sheet in both, spare second included |
| In an older shot only every fourth picture was drawn and the three between were mixed from their neighbours: two photographs lay over each other, a few pixels apart | Draw every picture of a move; the clip check looks for sharpness that rises and falls in a fixed beat |
| Cigarette smoke drawn as one even line read as a cable, and steam with a sharp edge as a pen drawing | Smoke is fine and even only for the first third, then wider, weaker and parted, and it drifts; steam has no edge at all |
| A small thing hidden from the camera alone left its shadow behind, a black spot on a pale door | What is taken out of a picture is taken out with its shadow |
| A piece shown alone began with a soft fade that lay on the first word, and the word was lost | A fade never lies on a word: the joiner measures where the first and last word begin and end, and shortens the fade |
| The line reckoned a street at night with less memory than it took, and the machine ended two big jobs | Read the real peak of every kind of job from its run and correct the line's number the same day |
| A check compared the grain of two joined stretches, called a good stretch different and stopped the filming without anyone noticing | When a job ends much sooner than planned, read its last lines before saying that it runs |
| After a stop, jobs came back into the line by themselves: a script around them handed in the next one | To stop a helper's work, stop the script that hands in the jobs first, then the jobs |

## Protecting people

| Rule | Why it is written down |
| --- | --- |
| News clips are checked frame by frame | Station reports carry names and faces the film must not show |
| The privacy check runs on every text file before every commit, and covers places, coordinates, map pins, file names and news links, not only the person's name | A name is not the only thing that identifies someone, and this repository is public |
| A figure that stands for a protected person is always dressed, seen from behind, and checked that way in every working picture | The rule covers test renders and contact sheets, not only the film |
| Graphics were loud: coloured key words, swinging photos, counting numbers, a sound for every move. The author: "don't make it too much on everything" | One idea at a time; the recording and the voice carry it. When a page of spoken words changes, the old one is fully gone before the next begins (`talk` in `never-fiction/gfx/story/scenes.py` now does this by itself) |
