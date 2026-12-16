# KIT_API (draft)

| pose | who | drawings | frames | total | loop | needs | returns |
|---|---|---|---|---|---|---|---|
| `e2_n28_stand` | nora28 | 2 | 24 24 | 48 | loop | | |
| `e2_n28_day` | nora28 | 2 | 24 24 | 48 | loop | `wear: 'day'` | |
| `e2_n12_stand` | nora12 | 2 | 24 24 | 48 | loop | | |
| `e2_n12_freeze` | nora12 | 3 | 4 24 24 | 52 | holds | | |
| `e2_n10_stand` | nora10 | 2 | 24 24 | 48 | loop | | |
| `e2_n28_chair` | nora28 | 2 | 24 24 | 48 | loop | `seat: bedroom.chair` | |
| `e2_n28_chair_sing` | nora28 | 2 | 12 12 | 24 | loop | `seat: bedroom.chair` | |
| `e2_n28_chair_laugh` | nora28 | 4 | 4 10 8 24 | 46 | holds | `seat: bedroom.chair` | |
| `e2_n28_chair_take` | nora28 | 3 | 6 6 12 | 24 | holds | `seat: bedroom.chair` `aimF: bedroom.standPhone` | |
| `e2_n28_chair_put` | nora28 | 3 | 6 6 12 | 24 | holds | `seat: bedroom.chair` `aimF: bedroom.standPhone` | |
| `e2_n28_chair_phone` | nora28 | 2 | 24 24 | 48 | loop | `seat: bedroom.chair` | |
| `e2_n28_chair_tap` | nora28 | 3 | 2 6 8 | 16 | holds | `seat: bedroom.chair` `phoneOpts: {screen: 'recorder', state: 'stopped', press: 'del'}` | |
| `e2_n28_chair_drop` | nora28 | 4 | 4 4 6 24 | 38 | holds | `seat: bedroom.chair` | |
| `e2_n28_chair_low` | nora28 | 2 | 24 24 | 48 | loop | `seat: bedroom.chair` | |
| `e2_n28_chair_ticket` | nora28 | 4 | 8 6 8 24 | 46 | holds | `seat: bedroom.chair` `aimF: machine.ticketFree` `ticketRot: machine.ticket.rot` | |
| `e2_n28_chair_pocket` | nora28 | 4 | 6 6 8 24 | 44 | holds | `seat: bedroom.chair` | |
| `e2_n28_chair_shake` | nora28 | 2 | 2 2 | 4 | loop | `seat: bedroom.chair` | |
| `e2_n28_rise` | nora28 | 3 | 6 6 12 | 24 | holds | `seat: bedroom.chair` | |
| `e2_n28_fetch` | nora28 | 2 | 8 12 | 20 | holds | `x: bedroom.marks.up.x` `y: bedroom.marks.up.y` `aimF: bedroom.standPhone` | |
| `e2_n28_carry` | nora28 | 4 | 4 4 4 4 | 16 | loop | `x: bedroom.marks.up.x` | |
| `e2_n28_bed_place` | nora28 | 2 | 8 12 | 20 | holds | `x: bedroom.marks.byBed.x` `y: bedroom.marks.byBed.y` `facing: -1` `aimF: bedroom.pillowPhone` | |
| `e2_n28_bed_sit` | nora28 | 2 | 6 12 | 18 | holds | `seat: bedroom.bedSeat` | |
| `e2_n28_bed` | nora28 | 2 | 24 24 | 48 | loop | `seat: bedroom.bedSeat` | |
| `e2_n28_bed_sing` | nora28 | 2 | 12 12 | 24 | loop | `seat: bedroom.bedSeat` | |
| `e2_n28_bed_flinch` | nora28 | 3 | 6 4 12 | 22 | holds | `seat: bedroom.bedSeat` | |
| `e2_n28_bed_tap` | nora28 | 3 | 6 6 12 | 24 | holds | `seat: bedroom.bedSeat` `aimF: msg.send` | |
| `e2_n28_bed_shake` | nora28 | 2 | 2 2 | 4 | loop | `seat: bedroom.bedSeat` `aimF: msg.send` | |
| `e2_n28_bed_stay` | nora28 | 3 | 8 24 24 | 56 | holds | `seat: bedroom.bedSeat` | |
| `e2_n28_aside` | nora28 | 4 | 4 6 4 10 | 24 | holds | `wear: 'day'` | |
| `e2_n28_relief` | nora28 | 3 | 6 6 24 | 36 | holds | `wear: 'day'` | |
| `e2_n28_camera_take` | nora28 | 3 | 8 6 16 | 30 | holds | `wear: 'day'` `aimF: hand` | |
| `e2_n28_camera_up` | nora28 | 2 | 6 16 | 22 | holds | `wear: 'day'` | |
| `e2_n28_camera_smile` | nora28 | 3 | 16 24 24 | 64 | holds | `wear: 'day'` | |
| `e2_n_bust` | C.noraFace | 2 | 24 24 | 48 | loop | | |
| `e2_ellie_sway` | ellie | 8 | 10 10 10 10 10 10 10 10 | 80 | loop | | |
| `e2_boy_laugh` | C.classKid | 7 | 6 4 4 4 4 8 12 | 42 | holds | `i: 'boy'` | |

| expression | value |
|---|---|
| `texts(g => K.ticket(g, 960, 540, 0.5, {admit: true, edge: 'NEGATIVE REINFORCEMENT', price: 1}))` | 0 |
| `texts(g => K.ticket(g, 960, 540, 1, {admit: true, edge: 'NEGATIVE REINFORCEMENT', price: 1}))` | 0 |
| `texts(g => K.ticket(g, 960, 540, 1, {}))` | 0 |
| `texts(g => K.ticket(g, 960, 540, 0.5, {}))` | 0 |
| `texts(g => K.machine(g, 960, 770, 5, {arm: 'offerUs', turn: 1}))` | 0 |
| `texts(g => K.machine(g, 960, 770, 1.15, {arm: 'offer'}))` | 0 |
| `texts(g => K.phone(g, 960, 540, 5.2, {screen: 'recorder', state: 'stopped'}))` | 0 |
| `texts(g => K.phone(g, 960, 540, 5.6, {screen: 'message', transcript: 1}))` | 0 |
| `texts(g => K.phone(g, 960, 540, 5.2, {screen: 'message', transcript: 1}))` | 0 |
| `texts(g => K.phone(g, 960, 540, 4, {screen: 'message', transcript: 1}))` | 0 |
| `texts(g => K.phone(g, 960, 540, 10, {screen: 'message', transcript: 1, reply: 'sent'}))` | 0 |
| `texts(g => K.phone(g, 960, 540, 6, {screen: 'draft'}))` | 0 |
| `texts(g => K.books(g, 300, 700, 0.5))` | 0 |
| `texts(g => K.studyD(g, {x: 0, y: 0, w: 960, h: 540}, {}))` | 0 |
| `texts(g => K.studyA(g, null, {}))` | 0 |
| `texts(g => K.studyB(g, null, {}))` | 0 |
| `texts(g => K.sixNotes(g, 600, 600, 1, {}))` | 0 |
| `texts(g => K.envelope(g, 960, 540, 0.4))` | 0 |
| `texts(g => K.sourceCard(g, 'D', 96, 54, {scale: 0.8}))` | 0 |
| `texts(g => K.machine(g, 960, 770, 5, {arm: 'offerUs', turn: 1, ticket: {seal: 1}}))` | 0 |
| `K.machine(g, 960, 770, 5, {arm: 'offerUs', turn: 1}).ticket` | 0 |
| `K.machine(g, 960, 770, 5.5, {arm: 'offerUs', turn: 1}).ticket` | 0 |
| `C.figure(g, 'nora28', {seat: K.bedroom.at({}).anchors.chair, pose: 'e2_n28_chair_ticket', drawing: 3}).ticket.s` | 0 |
| `C.figure(g, 'nora28', {seat: K.bedroom.at({}).anchors.bedSeat, pose: 'e2_n28_bed_tap', drawing: 1, aimF: K.bedroom.at({phone: 'pillow', phoneOpts: {screen: 'message'}}).anchors.phone.send}).handF` | 0 |
| `K.bedroom.at({phone: 'pillow', phoneOpts: {screen: 'message'}}).anchors.phone.send` | 0 |
| `K.bedroom.at({phone: 'pillow', phoneOpts: {screen: 'message'}}).anchors.phone.recDot` | 0 |
| `K.bedroom.at({phone: 'pillow', phoneOpts: {screen: 'message'}}).anchors.phone.play` | 0 |
| `EP.acts().map(a => a.act + ': ' + a.f0 + '-' + a.f1).join(', ')` | 0 |
| `EP.LINE('N28b')` | 0 |
| `EP.W('N28b', 'excited')` | 0 |
| `EP.W('N28b', 'anxious')` | 0 |
| `EP.W('N28b', 'nothing')` | 0 |
| `EP.W('N28b', 'highest')` | 0 |
| `EP.say(28, 'For a study')` | 0 |
| `EP.W('N29', 'clear')` | 0 |
| `EP.W('N28c', 'anxious')` | 0 |
| `EP.say(9, 'twenty-two people')` | 0 |
| `EP.W('N09b', 'image')` | 0 |
| `EP.hold('N13')` | 0 |
| `EP.cutAfter('N07b')` | 0 |
| `C.figure(g, 'ellie', {x: 1215, y: 930, scale: 0.93, facing: -1, baby: false, phone: false}).top` | 0 |
| `K.classroom.at({}).anchors.desks.map(r => r.map(d => d.x + ',' + d.y + ',' + d.s).join(' ')).join(' / ')` | 0 |
| `K.bedroom.at({}).anchors.deskSlots.map(d => d.x + ',' + d.y + ',' + d.s + (d.boy ? ',boy' : '')).join(' ')` | 0 |
| `K.ticketBars(g, {xs: [1240, 1380, 1520], floorY: 930}).gaps` | 0 |
| `C.gapSmile(g, {x: 0, y: 0, w: 400})` | 0 |
| `C.cameraHand(g, {x: 0, y: 0, s: 65, from: 'left', camera: K.camera}).camera` | 0 |
| `C.babyHand(g, {x: 0, y: 0, s: 300, curl: 1}).knuckles` | 0 |
| `C.slatHand(g, {x: 0, y: 0, s: 300, slip: 0}).knuckles` | 0 |
