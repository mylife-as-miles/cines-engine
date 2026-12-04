/* making-of staging helpers owned by team member c (see design/BUILD.md): global MKC, for C11-C16 (The D-Word).
   Drawn in the kits' look (flat fills, an even ink outline, Nunito), from t, nothing random.
     MKC.bg(c, color)                       the plain set in a colour
     MKC.hero(c, o)                         the film-maker ("you"), idle life (breath, drift, blinks) added; o.mood one of MKC.MOODS
                                            (smile, keen, wry, doubt, wince, oops, sober: open-eyed faces)
     MKC.studio(c, o)                       the shared studio (MK.studio's options), plus o.screen(g, x, y, w, h) on a wall monitor at o.rect
     MKC.authorChair(c, x, y, s, o)         the author's chair (MK.chair): the author's decisions land on it (no lettering in C11-C16:
                                            BUILD.md keeps "OSITA MILES" for C05 and C17's opening; o.label only where that allows)
     MKC.cursorTap(c, x, y, t0, o)          the author's "Go" (MK.cursorTap)
     MKC.deskTop(g, x, y, w), MKC.monitorStand(c, rect)   a desk; a monitor's stand under a clip
     MKC.clip(c, o)                         the frame and the poster still of the shot's active clip (the video lands on top); o.bezel
                                            'monitor' for moving clips (the standard), o.stand a stand under it
     MKC.still(g, key, x, y, w, h, o)       a real still in a frame (o.frame 'photo' a cream print|'screen'|'none', o.zoom, o.fx/fy focus, o.k pop)
     MKC.page(g, x, y, w, h, o)             a document with big rows (o.title, o.rows [{t, kind 'h'|'b'|'m'|'q', lit, done, strike}])
     MKC.note(g, x, y, w, text, o)          a note card with wrapped text (o.px 48, o.color, o.rot, o.head; o.body 0..1 the text's fade, o.strike 0..1)
     MKC.ring(g, x, y, rx, ry, k, o)        a hand-drawn ring, drawn on as k goes 0..1
     MKC.arrow(g, x0, y0, x1, y1, k, o)     an arrow drawn on as k goes 0..1
     MKC.wave(g, env, x, y, w, h, o)        a loudness envelope (MKC.DATA strings) as mirrored bars (o.n resamples to n bars)
     MKC.roll(g, notes, x, y, w, h, o)      a piano roll: notes [[beat, beats, 'Eb5']]
     MKC.meter(g, x, y, w, k, o)            a bar meter filling to k
     MKC.icon(g, name, x, y, s, o)          camera, lightbox, scissors, speaker, warn, flame, film, coin, ear, headphones, check, cross
     MKC.text(g, text, x, y, o)             a line of text in the kit's font (o.px, o.color, o.weight, o.align, o.mono)
     MKC.wrap(g, text, maxW)                the lines of a wrapped text at the current font
     MKC.slideIn(t, t0, d)                  0..1 settle for things that slide in
     MKC.litChip(g, t, text, x, y, a, b, o) a chip naming a sound clip: dim before it plays (a..b), lit with a speaker while it plays */
(function () {
  const MKC = {};
  const INK = '#1c1c1c', TEAL = '#3A8594', ORANGE = '#EC9547', CREAM = '#FFF6E6', RED = '#D14A44', PLUM = '#7A3E5C';
  const FONT = "'Nunito', 'Inter', 'DejaVu Sans', sans-serif", MONO = "'DejaVu Sans Mono', 'Menlo', monospace";
  MKC.C = { INK, TEAL, ORANGE, CREAM, RED, PLUM, GOLD: '#F2C14E', GREEN: '#5BAE6A', LILAC: '#E4D5EE', ROSE: '#EFD3CB', MINT: '#CFE3DA', SAND: '#F3DDB6', SKY: '#CFE0EC', DARK: '#2B2F36' };
  MKC.DATA = /*DATA*/{"theme":{"hz":10,"e":"0L`^a`b^_bcbdba`[a]^[]a_`^[aZZ_`b_Z\\Va^[^Xa_]^`b__a`a[XXVa`\\]_a^[a_b`\\_\\c__cbb_]a`b`_ab_`bbbc``]Xa\\^[[a]^]YaZ\\`ab`\\^S``]\\]`^[_Z___\\_c__^Sa_^\\]b_`^X`^]`_b]_`Vacac_b_bbab__b`ba`b^baaa^ba`b`bba``aaac_b`abbc`abaca`aaa``]_^Z]]R]\\^T`a^aaVba`cabcbcc^Z[TY\\YU[Rd`_`]^^]][ZZ[^`^X\\\\Zb_]^W[[\\X```abca`b`]b_]]S`_\\^\\a\\\\a\\b`]a\\`]^ba`]\\aZa\\\\aZba^abc`a[V`Z^\\V`^_\\Za]^`ab^\\\\T^Y[[\\`\\\\a\\a^_^\\`\\]\\W`_]][`]\\`]a_^`Y_Z^ba`]__Xa^]`[`_]bcb]`ZW`\\^]Va\\\\`^`]^`^`^\\\\U`[]\\Z`[]a]`a`^Zb^\\__c`^^[c`_^b`^]\\[b`]`^b`^_^ba^aaba_a^YYWY`caa``_]][[[\\\\^^]^______^^ZS^b]c``WPKLJFB?;9:9620000000000000000000000000","cut":[20.903,22.9]},"k5voice":{"hz":25,"t0":24.0,"e":"7565467:7301546634646247745558685454>FHSVJ6FFTWRDXZZWPEA:00100000DMSVWZWPKPXTOHHUUOEMPQSPOOOORQPONNPROFGHRQQPPRPPRMMB<FQMOM<IJNL@=MOO;FBQLLH=<CNJHJ>63"},"sting":{"hz":25,"at":28.2,"e":"X[[ZYWG>NUTSQ\\\\[XUNABTUUOX][ZYVMEA>=<R\\]YXXR]^\\\\\\ZXXXYYYYYXRLE>8300000"},"lonely":{"hz":4,"t0":255.0,"t1":395.0,"voice":";9;;^\\[UR620>000000070000000000000SUMWH0SWZX100000000000000009445016903227600=BEJJJKMLIPJC<5000000002GKGFDOOQPNG6C=0034240TPMQM>00000IFLMJPIMKBE82000000000000000000000000000000000000000000000000000000000000000000000000<6454023534246:10000000000000000000000000000000000000000000000ONF0000000000000000FA0000000000A20000000000000000000000000M000000000000000000000000000>3RS@3020009?039SYTXL:;ZVWQRPVKXZUZPWTWLWX\\F=;YQN:0004;000000000000000000000000000000000000000000000000000RG?00000000000000000GQK>0000009G;000000000000200000000000000000002@000000000000000000000","bg":"5453514007652598::;9;:=<=<<<==>>=<91004;947CF:HAD8D7?6@7987883:6C:B=?A<8A?I<000>0:00?0=00?:942353123300E0UIFKF@;B<@PNJKHMI90000CDDEN;100000000003@BB@=?>?>>>??934658344:3456345854557F?88?6C:67:JAKP<55<=?79:7777889::<:88<7=98;=<=<><<<<<NLLL6HA<86577878897:9<:88;;;9:;::8:;987897789787903@IA96@@53<79<?KBC87CI?7R?9RI?<896@<<?A>ONSA9776C>=>65?78769<698@A@CBLDAFBIFGHHJK?@@C==B@DA@=JBJAE8@0036400000000000000000?300010009GGGD8EFBBBAEF>@@@@?@@BB@?DADA>A>=?><<<;;:;=;9:::<<;=<;<A?:498798:;;<:;<:L:F<AEFWB=<??=AHM>A?A>><;=<==UM;=A<;<<<<;;=::::<:FPC>@000000000000000000","bgAfter":"5453514007652598::;9;:=<=<<<==>>=<91004;947CE380303000000000000020100000008000000000000000000000000000030D85:500100?=9=ALI90000CDDAE00000000000000110000000000000000000000000000000005000002000090:?00000000000000000000000000000000000000=;;;07000000000000000000000000000000000000589787903@F800000000000:12002800A00A800000000000>=B00000200000000000000000021;3051855779:00020010300095CAE8@0036400000000000000000?300010009D@9304511104400000000110030300000000000000000000000000000000000000000000;050035F10000007<000000000000C<0000000000000000004?204000000000000000000","music":"00000000000000000000000000000000000000000000000000000000086200>EGEEC?>><:;<<<RURPUPOM[TJEEEDRYVURLHHFFBBA?@LQOLGEFDA>=<:75TYUQOOXYYYVRWUSVXVUROLJHFEEEEELSPMKHEB?<::85422110000MLJJC=9HSQOMIFECA?=:98PVUSVWVSYXUVWPOQWWQYVRKYVRJFEDKUPOMIFEC@>=>>=QYVUQMIGSROPHC?PUTRVWVSTSOSSMLPVTOKKFCWRMF?B@JURPNKHGECA@A@@TVSQWUUT]XVUTVSVYYWZXX[XWYXZXWYXVUWW[[\\ZZW\\XWXVWWVY[ZXUVYXWUXZXTXYXXZXXX^VPUWUUXXXV\\VVWZZYYZXVYZ\\\\]\\Z[[Z^[ZWXXX[VXZXYWTVWWXVSTUUQKPQOKJMGHGA:<21106=@BBKLIGC@=;989:8=CDB?B>=?A@@@?@A@===><:36971000EPPOMJHIHFFHJIHHJKJHIJJMLJNPNKNNQNNNKNNMLJNOL000000000000000000","lines":[[285.2,287.4],[324.3,326.4],[350.2,359.0]],"lonely":[266.4,390.5],"cueA":266.29},"stan1":{"hz":25,"e":"000RRTTUTFJSG=1BJSUM@CI7>NPK>RSOOOLKHA<451276IOOMMJBDQTRPJBE==2:DJQMIDFEMMNOMKDELLLJ>FJE=5"},"stan2":{"hz":25,"e":":<H[XW[_\\IIZ[SESW^\\ZPUZ[XQ\\OLYQHJ\\ZZWTVVVQF=<"},"refs":{"STAN":"3@WZZZ\\\\OOZOF5GQX\\UGHP>ETWSGW[VWUTROIB54336;OUVTTQIHWZYXQILFD8:KMXUPJLLSTUUURMISRSQGLQMD7","KAREN":"00YQA>;X\\UQTSLKVYUUL9WXSNWSPVWWQNN?009=;7ZWTSOTWRJFPWPZXTQ@0","CHAZ":"04LSW^\\X@:SYUSH2001000=R[TG9GTZXOJQXYQVTUVVM00000000003MZZXZVFGTZPIJHFAXWZ\\YWUSRRPLKE40","RON":"07YXVVKYZQGZXVHTJ9;W\\ZTQPQPMC50000000006HS][WMPZYZWTH=>EIG90","PIPER":"00T\\]XYZTOP\\SZWUGJ9JYWZZYRJHCAKUOF7CWZXK3ACOTSSUWU;34SZXOIIWZYXVTN@00000000001X[NNXXXXXWO9@ZXI9RVOHB000000000007XYJ?VXUPC0","GARY":"04][RU[LHGR_\\ZYK?JXWM9YU@?<LSZXVMYXGAKVNHHE\\Y@:JINRRMANOAALIGFHUVQSOFSTAGMSZGKNIF700000000003W`X@ZZOO[[XGBPYVRQYXFEIIVXZZVSNAKSAFTZWYHPOGIPOEEAXXSQQRSO578875001DD^[R\\Y[YXQR[VRIIOTLHQSHVL@DXYVWTFCF8TXE30INRIJ@20000000000\\`]^\\RBKGFC600000000005]]YTMJH00HHA70","ANNOUNCER":"7AX\\[WFFVWWSJYYWTBJZYH=UO[USEOFGU:L?[[ZYVTUVTM@UXVWVQ8QXR:FS\\XUUSPSRRL;600000@D\\ZXUB?M]YUK=UVH?TSWYP<TWXXVMIIQPP>@UPAVYVOEDYXPNXYZ[YXUQUTKAIO?AB^WVVTVUL80000000239L[ZVAAX[W?7D[YZZSYWZV>IX[TUWMLXVTTSKJ7QWOX7EYXKJV][ZYTF>IZTH[ZZWRHTTRQN?CQYVY[YVWTEFRUTO>6"},"k5":{"hz":20,"take":"UMAOXFHULETREPR@IRNMMQPOMOKQLKNMQGL=QOILDNDALOM<EMNRTSRSRSSRSSRSBEA86<?N5;:H36>D94;QWSLK>XYXWSM81253547646775AMSYR8544546967MT[ZT9OWTM847626CXTG=KXVKIVWRSTTS?17DCBBDCCFFDHIIHJHGIHHHKKJJIGGGGHGFRRBDRMAOQBBROB@IQHDJOR>JCQO@ICOOCIAOO;I;INLI3>EJLNKJLKZTGFBXURGC8OWTU744NYWV513KZWW123KUWS028PUWG31?KMC53;GH769BH78;AB4777E>778<;=66PYWXTCMXNHHEDVWZXURQPMJE533125<PVZWSA4AA70333478:6997WUTKXVIWVQQI7=ZXRNONJ934213337524GTZYTXKQWTLSETPFND@TVPOLH;831245466866>JZYRLVXXSL<@EF811301556685546687989:;7678887788699798;99687BHRUFBGUVIV[YTF@8130312FOWX[UMQWRKHUSJMPSROONRRPOOPRMFHSSQPRPROL<FQMOEIKO>HNPHFHPLIIBMLJGE@?","voice":"UM>OXE>ULETRDPR@CRNLMQPOMOKQLDMMQGL<QOHLANCALOM<EMNRTSRSRSSRSSRSB>?35<?N3;:H15=D71;QWSLK>XYXWTM80120424304453@MSYR7422304735MT[ZT8OWTM814305CXTG<KXVKIVWRSTTS?0000000000012223410100000000000000<QQACRM=NQABRO44IQHDJOR=JCQO@ICOOCIAOO:I;INLH1>EJHIIJLKZTGD<XURGC6OWTU621NYWV400KZWW000KUWS007PUWG00?KMC00:GH427BH659AB1345E=424:9303PYWXTCMXNGGECVWZXURQPMJE521003<PVZWSA3@A7010126694434WUTKXVIWVQQI7=ZXRNONJ923000025403FTZYTXKQWTLSETPFND@TVPOLH;700023245554>JZYRLVXXSL<?EF800100235201224364746894134663355366365867455BGRUFBGUVIV[YTF@7000000FOUWZULPWRKHUSJMPRROONRROONPRLFHRQQPRPQOL;?QMOCHKO=AMPHEHPLI>8LLJG=3","bg":"003100E400000000@230000000000G0000000030;060000000000000001000000A0000000000000000000000000400000000000000000000000000000000000000000000000000000000000000000004CBBADCCFECHIIGIHGIHGGKKJJHGGGGGGD?;00006200000@>400000000000000000000000000000000EH:300000:<700000000000000000000000000000000000000000000000000000000000000000000092000000000000000000000000000000000000000000000000000340000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000400000000111111100001000000013000100000000000000000000000000KKF69A000200000800004000C70500<G7:001100@=0055000D>00300=0E>;090?>"},"pa":{"edges":[60,74,90,110,135,166,203,249,305,374,458,562,688,844,1034,1267,1553,1903,2332,2858,3503,4292,5260,6446,7900],"before":[-30.8,-30.3,-29.8,-22.7,-8.5,0.0,-0.6,-5.1,-3.1,-4.7,-5.3,-9.9,-10.4,-10.8,-14.4,-17.9,-22.6,-25.8,-23.6,-28.2,-28.0,-30.6,-34.1,-38.3],"after":[-47.5,-48.2,-46.8,-41.1,-28.6,-19.6,-17.7,-13.9,-3.3,-0.8,0.0,-4.8,-5.6,-6.5,-10.8,-14.1,-16.3,-19.1,-16.8,-22.9,-27.9,-36.3,-45.7,-55.6],"hz":25,"l15":"CB>S\\XVPQ[]XRSU\\^a][`_aWWY__\\^\\WZ]]\\\\[XTQ[X[VRTXXQSZYWYYUVOX^XY`_`^ZZ[\\Z\\SSOTVQ[ZZWUSPORRQOON"}}/*END DATA*/;

  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  function rr(g, x, y, w, h, r) { r = Math.min(r, w / 2, h / 2); g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
  function fs(g, fill, lw) { if (fill) { g.fillStyle = fill; g.fill(); } if (lw) { g.lineWidth = lw; g.strokeStyle = INK; g.lineJoin = 'round'; g.stroke(); } }
  MKC.rr = rr; MKC.fs = fs;
  const pop = k => { if (k == null || k >= 1) return 1; const e = clamp(k, 0, 1); return Math.max(0.35, 0.35 + 0.65 * (1 + 2.2 * Math.pow(e - 1, 3) + 1.2 * Math.pow(e - 1, 2))); };
  MKC.pop = pop;
  MKC.slideIn = (t, t0, d) => { const u = clamp((t - t0) / (d || 0.5), 0, 1); return 1 - Math.pow(1 - u, 3); };

  // ------------------------------------------------------------ text
  MKC.text = function (g, text, x, y, o) {
    o = o || {}; const px = o.px || 48; g.save(); g.font = (o.weight || 800) + ' ' + px + 'px ' + (o.mono ? MONO : FONT);
    g.textAlign = o.align || 'left'; g.textBaseline = o.base || 'middle';
    if (o.outline) { g.lineJoin = 'round'; g.lineWidth = px * 0.16; g.strokeStyle = INK; g.strokeText(text, x, y); }
    g.fillStyle = o.color || INK; g.fillText(text, x, y); const w = g.measureText(text).width; g.restore(); return w;
  };
  MKC.wrap = function (g, text, maxW) {
    const out = []; let cur = '';
    for (const wd of String(text).split(' ')) { const tr = cur ? cur + ' ' + wd : wd; if (g.measureText(tr).width > maxW && cur) { out.push(cur); cur = wd; } else cur = tr; }
    if (cur) out.push(cur); return out;
  };

  // ------------------------------------------------------------ set and hero
  MKC.bg = function (c, color) { c.set('plain', { color: color || MKC.C.ROSE }); };
  // the hero with idle life: a breath, a slow drift of the head, the kit's own blinks; o passes through to c.fig
  MKC.hero = function (c, o) {
    o = o || {}; const t = c.t, s = o.s || 0.6;
    const idle = { dy: -FILM.breath(t, 3) * s, turn: (o.turn || 0) + 0.06 * FILM.wob(t, 0.2, 41), nod: (o.nod || 0) + 0.06 * FILM.wob(t, 0.3, 43) };
    if (o.still) { idle.turn = o.turn || 0; idle.nod = o.nod || 0; }
    const m = o.mood ? MKC.MOODS[o.mood] : null;   // o.mood: an open-eyed face from MKC.MOODS (expr + faceOver)
    return c.fig('hero', Object.assign({ x: 1640, y: 1010, s, face: -1, pose: 'stand', expr: 'neutral' }, m || {}, o, idle, o.dy != null ? { dy: o.dy + idle.dy } : {}));
  };
  // the hero's faces beyond the kit's: open eyes wherever he is looking at something (the kit's 'happy' shuts them)
  MKC.MOODS = {
    smile: { expr: 'neutral', faceOver: { brows: { lift: 0.06, tilt: 0, arch: 0.34 }, mouth: { k: 'grin', w: 0.3 }, cheeks: 1 } },          // pleased, eyes on the thing
    keen: { expr: 'neutral', faceOver: { brows: { lift: 0.1, tilt: 0.02, arch: 0.36 }, eyes: { r: 1.08, pupil: 0.95 }, mouth: { k: 'smile', w: 0.2, c: 0.07 } } },   // interested
    wry: { expr: 'neutral', faceOver: { browL: { lift: 0.1, tilt: 0, arch: 0.34 }, browR: { lift: 0.0, tilt: -0.04, arch: 0.14 }, eyes: { lid: 0.22, pupil: 1 }, mouth: { k: 'smirk', w: 0.17 } } },
    doubt: { expr: 'confused' },
    wince: { expr: 'neutral', faceOver: { brows: { lift: 0.02, tilt: 0.16, arch: 0.06, thick: 1.2 }, eyes: { k: 'squeeze' }, mouth: { k: 'grit', w: 0.17, h: 0.08 } } },
    oops: { expr: 'worried', faceOver: { mouth: { k: 'grit', w: 0.15, h: 0.07 } } },
    sober: { expr: 'firm', faceOver: { eyes: { lid: 0.12, pupil: 1 } } },
  };

  // ------------------------------------------------------------ real media
  // a still in a frame. o: frame 'photo' (white border, shadow) | 'screen' (dark bezel) | 'none'; zoom (crop in), fx, fy (the
  // crop's centre, 0..1 of the image); k (pop-in 0..1); alpha; rot (deg); label (a chip under it); dim
  MKC.still = function (g, key, x, y, w, h, o) {
    o = o || {}; const im = MK.img[key], s = pop(o.k), fr = o.frame || 'photo';
    g.save(); g.translate(x + w / 2, y + h / 2); if (o.rot) g.rotate(o.rot * Math.PI / 180); g.scale(s, s); g.translate(-w / 2, -h / 2);
    if (o.k != null && o.k < 1) g.globalAlpha *= clamp(o.k * 3, 0, 1);
    if (o.alpha != null) g.globalAlpha *= o.alpha;
    const b = fr === 'photo' ? 14 : fr === 'screen' ? 20 : 0;
    if (fr !== 'none') { g.fillStyle = 'rgba(28,28,28,0.2)'; rr(g, -b + 12, -b + 14, w + 2 * b, h + 2 * b, fr === 'screen' ? 24 : 6); g.fill(); rr(g, -b, -b, w + 2 * b, h + 2 * b, fr === 'screen' ? 24 : 6); fs(g, fr === 'screen' ? '#2E323A' : '#F3E3C8', 4.6); }   // a still is a cream-framed print (the standard)
    g.save(); g.beginPath(); g.rect(0, 0, w, h); g.clip();
    if (im) {
      const z = o.zoom || 1, ir = im.width / im.height, r = w / h; let sw, sh;
      if (o.fit === 'contain') { const kk = Math.min(w / im.width, h / im.height); g.fillStyle = o.matte || '#EFE6DA'; g.fillRect(0, 0, w, h); g.drawImage(im, (w - im.width * kk) / 2, (h - im.height * kk) / 2, im.width * kk, im.height * kk); }
      else {
        if (ir > r) { sh = im.height; sw = sh * r; } else { sw = im.width; sh = sw / r; } sw /= z; sh /= z;
        const cx = clamp((o.fx == null ? 0.5 : o.fx) * im.width, sw / 2, im.width - sw / 2), cy = clamp((o.fy == null ? 0.5 : o.fy) * im.height, sh / 2, im.height - sh / 2);
        g.drawImage(im, cx - sw / 2, cy - sh / 2, sw, sh, 0, 0, w, h);
      }
    } else { g.fillStyle = '#556'; g.fillRect(0, 0, w, h); }
    if (o.dim) { g.fillStyle = 'rgba(12,10,16,' + o.dim + ')'; g.fillRect(0, 0, w, h); }
    if (o.over) o.over(g, w, h);
    g.restore();
    g.beginPath(); g.rect(0, 0, w, h); g.lineWidth = fr === 'none' ? 4.6 : 2.6; g.strokeStyle = INK; g.stroke();
    if (o.label) MK.chip(g, o.label, w / 2, h + b + 46, { px: o.labelPx || 48, color: o.labelColor || TEAL });
    g.restore();
  };
  // the image-space point (u, v in 0..1 of the image) as drawn by MKC.still with the same rect and options (for rings, arrows)
  MKC.at = function (key, x, y, w, h, o, u, v) {
    o = o || {}; const im = MK.img[key]; if (!im) return [x + u * w, y + v * h];
    const z = o.zoom || 1, ir = im.width / im.height, r = w / h; let sw, sh;
    if (ir > r) { sh = im.height; sw = sh * r; } else { sw = im.width; sh = sw / r; } sw /= z; sh /= z;
    const cx = clamp((o.fx == null ? 0.5 : o.fx) * im.width, sw / 2, im.width - sw / 2), cy = clamp((o.fy == null ? 0.5 : o.fy) * im.height, sh / 2, im.height - sh / 2);
    return [x + (u * im.width - (cx - sw / 2)) / sw * w, y + (v * im.height - (cy - sh / 2)) / sh * h];
  };
  // the clip the shot is playing now: its frame (MK.clipFrame) and its poster still (out/media/c/<name>.jpg, registered as the clip's
  // name) inside the rect. The real video lands on top in the final picture. o: bezel ('none' for full bleed), label
  // After the last entry ends (its .to), an entry's o.hold (a poster key: the clip's last frame) holds on the monitor until the shot ends.
  MKC.clip = function (c, o) {
    o = o || {}; const L = c.shot.clips || [], act = L.filter(k => c.st >= (k.from || 0) - 1e-6 && (k.to == null || c.st < k.to)).pop();
    const done = act ? null : L.filter(k => k.to != null && c.st >= k.to).pop(), cl = act || done || L[0], key = (done && done.hold) || cl.poster || cl.name;
    if (o.stand) MKC.monitorStand(c, cl.rect);
    MK.clipFrame(c, cl, o.stand ? Object.assign({}, o, { label: null }) : o); const [x, y, w, h] = cl.rect; const g = c.g; g.save(); c.screen();
    if (o.stand && o.label) MK.chip(g, o.label, x + w / 2, y + h + 140, { color: o.labelColor || TEAL, px: o.labelPx || 48 });
    if (MK.img[key]) MK.drawImg(g, MK.img[key], x, y, w, h, 'cover');
    g.restore(); c.reset();
  };

  // a monitor's stand under a screen rect (screen space): the neck and the foot
  MKC.monitorStand = function (c, r) {
    const g = c.g, [x, y, w, h] = r, cx = x + w / 2, by = y + h + 20; g.save(); c.screen();
    g.beginPath(); g.moveTo(cx - 46, by - 4); g.lineTo(cx + 46, by - 4); g.lineTo(cx + 62, by + 62); g.lineTo(cx - 62, by + 62); g.closePath(); fs(g, '#4A4F59', 4);
    rr(g, cx - 170, by + 56, 340, 24, 10); fs(g, '#3D414A', 4); g.restore(); c.reset();
  };
  // the studio (one room for the whole film): MK.studio (the shared room and its furniture, by its options), plus o.screen(g, x, y, w, h)
  // filling a monitor on the wall at o.rect. Returns MK.studio's anchors with rect.
  MKC.studio = function (c, o) {
    o = o || {}; const g = c.g; let A;
    if (MK.studio) A = MK.studio(c, o); else { if (window.MKA) MKA.studio(c); else MKC.bg(c, '#F4C98E'); A = {}; }
    const r = o.rect || [110, 110, 1200, 675];
    if (o.screen) { const [x, y, w, h] = r; rr(g, x - 22, y - 22, w + 44, h + 44, 24); fs(g, '#2E323A', 4.6); g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); o.screen(g, x, y, w, h); g.restore(); g.beginPath(); g.rect(x, y, w, h); g.lineWidth = 2.8; g.strokeStyle = INK; g.stroke(); }
    A.rect = r; return A;
  };
  // the studio desk: its top at y
  MKC.deskTop = function (g, x, y, w, floorY) { if (MK.desk) return MK.desk(g, x, y, w, floorY || 1000); if (window.MKA) return MKA.desk(g, x, y, w, floorY || 1000); rr(g, x, y, w, 36, 10); fs(g, '#C98A55', 4.6); };
  // the author's chair (the author is never drawn: their decisions land on it): MK.chair, o.label lettered on its back
  MKC.authorChair = function (c, x, y, s, o) {
    o = o || {}; const g = c.g;
    if (MK.chair) return MK.chair(g, x, y, s, Object.assign({ name: o.label }, o));
    const r = MKD.chair(g, x, y, s, {});
    if (o.label) { g.save(); g.translate(r.back[0], r.back[1] - 8 * s); g.scale(s, s); MKC.text(g, o.label, 0, 0, { px: 46, weight: 900, color: '#FFFFFF', align: 'center' }); g.restore(); }
    return r;
  };
  // the author's "Go": the shared cursor taps (x, y) at t0
  MKC.cursorTap = function (c, x, y, t0, o) {
    const g = c.g; if (MK.cursorTap) return MK.cursorTap(g, x, y, c.t, t0, o);
    return { tapped: c.t >= t0, k: c.t >= t0 ? 1 : 0 };
  };

  // ------------------------------------------------------------ paper
  // a document. rows: strings or {t, kind: 'h' (heading) | 'b' (body, default) | 'm' (mono) | 'q' (a quote), lit, done, strike,
  // dim, color, px}. o: title, titleColor, k (pop), typed (0..1 rows shown), rowGap, px (body size), scroll (px up), pad
  MKC.page = function (g, x, y, w, h, o) {
    o = o || {}; const s = pop(o.k);
    g.save(); g.translate(x + w / 2, y + h / 2); if (o.rot) g.rotate(o.rot * Math.PI / 180); g.scale(s, s); g.translate(-x - w / 2, -y - h / 2);
    if (o.k != null && o.k < 1) g.globalAlpha *= clamp(o.k * 3, 0, 1);
    rr(g, x + 14, y + 16, w, h, 18); g.fillStyle = 'rgba(28,28,28,0.18)'; g.fill();
    rr(g, x, y, w, h, 18); fs(g, o.paper || '#FFFFFF', 4.6);
    let top = y + 34;
    if (o.title) {
      const th = o.titleH || 100;
      g.save(); rr(g, x, y, w, th, 18); g.clip(); g.fillStyle = o.titleColor || TEAL; g.fillRect(x, y, w, th); g.restore();
      g.beginPath(); g.moveTo(x, y + th); g.lineTo(x + w, y + th); g.lineWidth = 3.4; g.strokeStyle = INK; g.stroke();
      g.font = '900 ' + (o.titlePx || 52) + 'px ' + (o.titleMono ? MONO : FONT); g.fillStyle = '#FFFFFF'; g.textBaseline = 'middle'; g.textAlign = 'left';
      let tt = o.title; while (g.measureText(tt).width > w - 60 && tt.length > 4) tt = tt.slice(0, -2) + '…';
      g.fillText(tt, x + 34, y + th / 2 + 2); top = y + th + 30;
    }
    g.save(); g.beginPath(); g.rect(x + 4, top - 14, w - 8, y + h - top + 6); g.clip();
    const rows = o.rows || [], n = o.typed == null ? rows.length : Math.floor(rows.length * o.typed + 1e-6);
    let cy = top - (o.scroll || 0); const pad = o.pad == null ? 40 : o.pad;
    for (let i = 0; i < n; i++) {
      const r = typeof rows[i] === 'string' ? { t: rows[i] } : rows[i]; const kind = r.kind || 'b';
      const px = r.px || (kind === 'h' ? (o.hPx || 50) : kind === 'm' ? (o.mPx || 38) : (o.px || 48));
      const lh = px * (kind === 'm' ? 1.4 : 1.32), gap = r.gap != null ? r.gap : (o.rowGap == null ? 12 : o.rowGap);
      g.font = (kind === 'h' || r.lit ? 900 : kind === 'm' ? 600 : 700) + ' ' + px + 'px ' + (kind === 'm' ? MONO : FONT);
      const lines = r.nowrap ? [r.t] : MKC.wrap(g, r.t, w - 2 * pad - (r.done != null ? 70 : 0) - (r.indent || 0));
      const hh = lines.length * lh;
      if (r.lit) { const a = typeof r.lit === 'number' ? clamp(r.lit, 0, 1) : 1; g.save(); g.globalAlpha *= a; rr(g, x + 16, cy - 8, w - 32, hh + 14, 12); g.fillStyle = r.litColor || '#FFE3B8'; g.fill(); g.lineWidth = 3.4; g.strokeStyle = ORANGE; g.stroke(); g.restore(); }
      g.textBaseline = 'middle'; g.textAlign = 'left'; g.fillStyle = r.color || (kind === 'h' ? (o.hColor || PLUM) : kind === 'q' ? '#4A3B52' : r.dim ? '#9AA0AA' : '#2D3340');
      lines.forEach((ln, j) => { g.fillText(ln, x + pad + (r.indent || 0), cy + j * lh + lh / 2); });
      if (r.strike) { const k = typeof r.strike === 'number' ? clamp(r.strike, 0, 1) : 1; g.save(); g.lineWidth = 7; g.strokeStyle = RED; g.lineCap = 'round'; lines.forEach((ln, j) => { const ww = g.measureText(ln).width; g.beginPath(); g.moveTo(x + pad + (r.indent || 0) - 6, cy + j * lh + lh / 2); g.lineTo(x + pad + (r.indent || 0) - 6 + (ww + 12) * k, cy + j * lh + lh / 2); g.stroke(); }); g.restore(); }
      if (r.done != null) { const k = typeof r.done === 'number' ? clamp(r.done, 0, 1) : (r.done ? 1 : 0); if (k > 0) MKC.icon(g, 'check', x + w - pad - 22, cy + lh / 2, 0.8, { color: '#3E9C5A', alpha: k }); }
      if (r.sub) { g.font = (r.subWeight || 800) + ' ' + (r.subPx || Math.round(px * 0.8)) + 'px ' + FONT; g.fillStyle = r.subColor || '#8A6F7E'; g.textAlign = 'right'; g.fillText(r.sub, x + w - pad - (r.done != null ? 80 : 0), cy + lh / 2); }
      r._y = cy; r._h = hh; cy += hh + gap;
    }
    g.restore(); g.restore();
    return { bottom: cy };
  };
  // a note card: o.px (48), color (paper), head (a small heading line), rot, k (pop), w; returns its height
  MKC.note = function (g, x, y, w, text, o) {
    o = o || {}; const px = o.px || 48; g.save(); g.font = '800 ' + px + 'px ' + (o.mono ? MONO : FONT);
    const lines = MKC.wrap(g, text, w - 64), hp = o.head ? (o.headPx || 34) : 0, h = 48 + (hp ? hp * 1.5 : 0) + lines.length * px * 1.28;
    const s = pop(o.k); g.translate(x + w / 2, y + h / 2); if (o.rot) g.rotate(o.rot * Math.PI / 180); g.scale(s, s); g.translate(-w / 2, -h / 2);
    if (o.k != null && o.k < 1) g.globalAlpha *= clamp(o.k * 3, 0, 1);
    rr(g, 10, 12, w, h, 14); g.fillStyle = 'rgba(28,28,28,0.18)'; g.fill(); rr(g, 0, 0, w, h, 14); fs(g, o.color || '#FFF1C9', 4);
    if (o.head) { g.font = '900 ' + hp + 'px ' + FONT; g.fillStyle = o.headColor || PLUM; g.textAlign = 'left'; g.textBaseline = 'top'; g.fillText(o.head, 32, 24); }
    g.font = '800 ' + px + 'px ' + (o.mono ? MONO : FONT); g.fillStyle = o.ink || INK; g.textAlign = 'left'; g.textBaseline = 'top';
    g.save(); if (o.body != null) g.globalAlpha *= clamp(o.body, 0, 1);
    lines.forEach((ln, i) => g.fillText(ln, 32, 24 + (hp ? hp * 1.5 : 0) + i * px * 1.28)); g.restore();
    if (o.strike > 0) lines.forEach((ln, i) => { const k = clamp(o.strike * lines.length - i, 0, 1); if (k <= 0) return; const ly = 24 + (hp ? hp * 1.5 : 0) + i * px * 1.28 + px * 0.56, ww = g.measureText(ln).width;
      g.save(); g.lineCap = 'round'; g.lineWidth = Math.max(7, px * 0.16); g.strokeStyle = RED; g.beginPath(); g.moveTo(24, ly); g.lineTo(24 + (ww + 16) * k, ly); g.stroke(); g.restore(); });
    if (o.stamp) o.stamp(g, w, h);
    g.restore(); return h;
  };

  // ------------------------------------------------------------ marks
  MKC.ring = function (g, x, y, rx, ry, k, o) {
    o = o || {}; if (k <= 0) return; k = clamp(k, 0, 1); g.save(); g.lineCap = 'round'; g.lineJoin = 'round';
    const a0 = -Math.PI * 0.62, span = Math.PI * 2.18 * k, n = 64;
    const pts = []; for (let i = 0; i <= n; i++) { const a = a0 + span * i / n, wob = 1 + 0.035 * Math.sin(i * 0.9 + 1.3); pts.push([x + Math.cos(a) * rx * wob, y + Math.sin(a) * ry * wob * (1 + 0.04 * i / n)]); }
    const path = () => { g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); };
    path(); g.lineWidth = (o.lw || 10) + 7; g.strokeStyle = INK; g.stroke(); path(); g.lineWidth = o.lw || 10; g.strokeStyle = o.color || '#FFD04A'; g.stroke(); g.restore();
  };
  MKC.arrow = function (g, x0, y0, x1, y1, k, o) {
    o = o || {}; if (k <= 0) return; k = clamp(k, 0, 1); const bend = o.bend == null ? 0.18 : o.bend;
    const mx = (x0 + x1) / 2 - (y1 - y0) * bend, my = (y0 + y1) / 2 + (x1 - x0) * bend;
    const P = u => [(1 - u) * (1 - u) * x0 + 2 * (1 - u) * u * mx + u * u * x1, (1 - u) * (1 - u) * y0 + 2 * (1 - u) * u * my + u * u * y1];
    g.save(); g.lineCap = 'round'; g.lineJoin = 'round';
    const stroke = (lw, col) => { g.beginPath(); for (let i = 0; i <= 40; i++) { const p = P(k * i / 40); i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]); } g.lineWidth = lw; g.strokeStyle = col; g.stroke(); };
    stroke((o.lw || 10) + 7, INK); stroke(o.lw || 10, o.color || '#FFD04A');
    if (k > 0.9) { const p = P(k), q = P(k - 0.04), a = Math.atan2(p[1] - q[1], p[0] - q[0]), L = o.head || 34;
      g.beginPath(); g.moveTo(p[0] + Math.cos(a) * 8, p[1] + Math.sin(a) * 8); g.lineTo(p[0] - Math.cos(a - 0.5) * L, p[1] - Math.sin(a - 0.5) * L); g.lineTo(p[0] - Math.cos(a + 0.5) * L, p[1] - Math.sin(a + 0.5) * L); g.closePath(); fs(g, o.color || '#FFD04A', 4); }
    g.restore();
  };

  // ------------------------------------------------------------ sound pictures
  MKC.envAt = (e, i) => (i < 0 || i >= e.length) ? 0 : (e.charCodeAt(i) - 48) / 61;
  // mirrored bars of an envelope string. o: from, to (indices), k (0..1 revealed left to right), color, bar (px), gap, gain (a
  // function of the index returning a multiplier, for dips), floor (0..1 cut, below it no bar), lw
  MKC.wave = function (g, e, x, y, w, h, o) {
    o = o || {};
    if (o.n) {   // resample to o.n bars (each the loudest of its slice), so every lane is drawn in the same bar style
      const a0 = o.from || 0, b0 = o.to == null ? e.length : o.to, step = (b0 - a0) / o.n; let r = '', r2 = '';
      for (let i = 0; i < o.n; i++) { let m = 48, m2 = 48; for (let j = Math.floor(a0 + i * step); j < Math.max(Math.floor(a0 + i * step) + 1, Math.floor(a0 + (i + 1) * step)); j++) { m = Math.max(m, e.charCodeAt(j) || 48); if (o.e2) m2 = Math.max(m2, o.e2.charCodeAt(j) || 48); } r += String.fromCharCode(m); r2 += String.fromCharCode(m2); }
      const gain = o.gain ? (i => o.gain(a0 + i * step)) : null, color = typeof o.color === 'function' ? (i => o.color(a0 + i * step)) : o.color;
      return MKC.wave(g, r, x, y, w, h, Object.assign({}, o, { n: 0, from: 0, to: o.n, e2: o.e2 ? r2 : null, gain, color, bar: o.bar || Math.max(3, w / o.n * 0.6) }));
    }
    const a = o.from || 0, b = o.to == null ? e.length : o.to, n = Math.max(1, b - a), bw = o.bar || Math.max(3, w / n * 0.62);
    const shown = o.k == null ? 1 : clamp(o.k, 0, 1), floor = o.floor == null ? 0.12 : o.floor;
    g.save(); g.lineJoin = 'round';
    for (let i = 0; i < n * shown; i++) {
      let v = MKC.envAt(e, a + i); if (o.e2) v += (MKC.envAt(o.e2, a + i) - v) * (o.k2 == null ? 1 : o.k2); if (o.add) v += o.add;
      v = clamp((v - floor) / (1 - floor), 0, 1); if (o.gain) v *= o.gain(a + i);
      const hh = Math.max(o.min == null ? 3 : o.min, v * h / 2), cx = x + (i + 0.5) * w / n;
      g.fillStyle = typeof o.color === 'function' ? o.color(a + i) : (o.color || TEAL); g.fillRect(cx - bw / 2, y - hh, bw, hh * 2);
    }
    if (o.line !== false) { g.beginPath(); g.moveTo(x, y); g.lineTo(x + w, y); g.lineWidth = 2; g.strokeStyle = 'rgba(28,28,28,0.35)'; g.stroke(); }
    g.restore();
  };
  const NOTE = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
  MKC.midi = n => { const m = /^([A-G])(b|#)?(-?\d)$/.exec(n); return 12 * (+m[3] + 1) + NOTE[m[1]] + (m[2] === 'b' ? -1 : m[2] === '#' ? 1 : 0); };
  // a piano roll: notes [[beat, beats, 'Eb5', label?]]; o: beats (span), lo, hi (midi range), color, k (0..1 shown), head (playhead
  // beat), names (draw the note names on the bars), keys (a keyboard strip at the left, px)
  MKC.roll = function (g, notes, x, y, w, h, o) {
    o = o || {}; const lo = o.lo || 55, hi = o.hi || 80, span = o.beats || 8, keys = o.keys == null ? 70 : o.keys;
    const rowH = h / (hi - lo + 1), X = b => x + keys + (b / span) * (w - keys), Y = m => y + (hi - m) * rowH;
    g.save(); rr(g, x, y, w, h, 14); fs(g, o.paper || '#FBF4EA', 4); g.save(); rr(g, x, y, w, h, 14); g.clip();
    for (let m = lo; m <= hi; m++) { const blk = [1, 3, 6, 8, 10].includes(((m % 12) + 12) % 12); if (blk) { g.fillStyle = 'rgba(60,40,60,0.07)'; g.fillRect(x + keys, Y(m), w - keys, rowH); }
      if (keys) { g.fillStyle = blk ? '#3B3540' : '#FFFFFF'; g.fillRect(x, Y(m), keys - (blk ? 22 : 0), rowH); g.strokeStyle = 'rgba(28,28,28,0.25)'; g.lineWidth = 1; g.strokeRect(x, Y(m), keys, rowH); } }
    for (let b = 0; b <= span; b++) { g.beginPath(); g.moveTo(X(b), y); g.lineTo(X(b), y + h); g.lineWidth = b % 4 === 0 ? 2.4 : 1; g.strokeStyle = 'rgba(28,28,28,' + (b % 4 === 0 ? 0.3 : 0.12) + ')'; g.stroke(); }
    const shown = o.k == null ? 1 : o.k;
    for (const [b, d, n, lab] of notes) {
      if (b / span > shown) continue; const m = typeof n === 'number' ? n : MKC.midi(n); const u = clamp((shown * span - b) / d, 0, 1);
      const nx = X(b), nw = Math.max(8, (X(b + d) - nx) * u - 3), ny = Y(m) + 1.5, nh = Math.max(6, rowH - 3);
      rr(g, nx, ny, nw, nh, Math.min(8, nh / 2)); fs(g, o.color || ORANGE, 2.6);
      if (o.names && nw > 40) { g.font = '900 ' + Math.min(30, nh * 0.85) + 'px ' + FONT; g.fillStyle = INK; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText(lab || n, nx + 8, ny + nh / 2 + 1); }
    }
    if (o.head != null) { const hx = X(o.head); g.beginPath(); g.moveTo(hx, y); g.lineTo(hx, y + h); g.lineWidth = 5; g.strokeStyle = RED; g.stroke(); }
    g.restore(); rr(g, x, y, w, h, 14); fs(g, null, 4); g.restore();
    return { X, Y, rowH };
  };
  MKC.meter = function (g, x, y, w, k, o) {
    o = o || {}; const h = o.h || 56; g.save(); rr(g, x, y, w, h, h / 2); fs(g, '#FFFFFF', 4);
    g.save(); rr(g, x, y, w, h, h / 2); g.clip(); g.fillStyle = o.color || '#5BAE6A'; g.fillRect(x, y, w * clamp(k, 0, 1), h); g.restore(); rr(g, x, y, w, h, h / 2); fs(g, null, 4); g.restore();
  };

  // ------------------------------------------------------------ icons (s = 1: about 200 px)
  MKC.icon = function (g, name, x, y, s, o) {
    o = o || {}; g.save(); g.translate(x, y); g.scale(s, s); if (o.rot) g.rotate(o.rot); g.lineJoin = 'round'; g.lineCap = 'round';
    if (o.alpha != null) g.globalAlpha *= o.alpha;
    const L = 5;
    if (name === 'camera') {   // a film camera: body, two reels, a lens
      rr(g, -95, -30, 150, 100, 14); fs(g, '#4A4F59', L);
      g.beginPath(); g.arc(-55, -62, 36, 0, 7); fs(g, '#6B7280', L); g.beginPath(); g.arc(20, -62, 36, 0, 7); fs(g, '#6B7280', L);
      [-55, 20].forEach(cx => { g.beginPath(); g.arc(cx, -62, 9, 0, 7); fs(g, INK); });
      g.beginPath(); g.moveTo(55, 0); g.lineTo(105, -26); g.lineTo(105, 66); g.lineTo(55, 40); g.closePath(); fs(g, '#3B3F48', L);
      g.beginPath(); g.arc(-20, 20, 18, 0, 7); fs(g, '#E5675C', 4);
    } else if (name === 'lightbox') {   // an animator's light box: a sloped desk, the glass lit from below, a peg bar, a sheet with two onion-skinned poses
      g.beginPath(); g.moveTo(-130, 80); g.lineTo(130, 80); g.lineTo(104, -80); g.lineTo(-104, -80); g.closePath(); fs(g, '#B98C5E', L);
      const gl = g.createRadialGradient(0, 4, 10, 0, 4, 110); gl.addColorStop(0, '#FFFBE0'); gl.addColorStop(1, '#F6DC7A');
      g.beginPath(); g.moveTo(-100, 62); g.lineTo(100, 62); g.lineTo(82, -62); g.lineTo(-82, -62); g.closePath(); g.fillStyle = gl; g.fill(); g.lineWidth = 4; g.strokeStyle = INK; g.stroke();
      g.save(); g.globalAlpha *= 0.55; g.beginPath(); g.ellipse(0, 10, 150, 110, 0, 0, 7); const halo = g.createRadialGradient(0, 10, 60, 0, 10, 150); halo.addColorStop(0, 'rgba(255,240,170,0.6)'); halo.addColorStop(1, 'rgba(255,240,170,0)'); g.fillStyle = halo; g.fill(); g.restore();
      rr(g, -70, -50, 140, 104, 3); fs(g, 'rgba(255,255,255,0.78)', 3);   // the drawing sheet
      g.save(); g.setLineDash([5, 6]); g.beginPath(); g.moveTo(-50, -26); g.quadraticCurveTo(-18, -66, 12, -12); g.quadraticCurveTo(26, -44, 46, -20); g.lineWidth = 2.5; g.strokeStyle = 'rgba(90,110,150,0.6)'; g.stroke(); g.restore();   // the arc of the bounce
      g.beginPath(); g.arc(-34, -28, 15, 0, 7); g.fillStyle = 'rgba(120,160,220,0.35)'; g.fill(); g.lineWidth = 3; g.strokeStyle = 'rgba(70,110,190,0.75)'; g.stroke();   // pose 1, the onion skin
      g.beginPath(); g.ellipse(12, -2, 19, 12, 0, 0, 7); fs(g, '#E5675C', 3.4);   // pose 2, squashed on the bounce
      g.beginPath(); g.moveTo(-54, 12); g.lineTo(54, 12); g.lineWidth = 3; g.strokeStyle = '#6B4E3A'; g.stroke();   // the floor line
      rr(g, -46, -72, 92, 16, 6); fs(g, '#8D99A6', 3); [-30, 0, 30].forEach(px => { rr(g, px - 6, -78, 12, 26, 4); fs(g, '#C3CBD4', 2.6); });   // the peg bar
    } else if (name === 'scissors') {
      g.beginPath(); g.arc(-60, 40, 26, 0, 7); fs(g, '#E5675C', L); g.beginPath(); g.arc(-60, -40, 26, 0, 7); fs(g, '#E5675C', L);
      g.beginPath(); g.moveTo(-40, 26); g.lineTo(90, -24); g.lineTo(96, -14); g.lineTo(-30, 40); g.closePath(); fs(g, '#D9DEE5', L);
      g.beginPath(); g.moveTo(-40, -26); g.lineTo(90, 24); g.lineTo(96, 14); g.lineTo(-30, -40); g.closePath(); fs(g, '#D9DEE5', L);
      g.beginPath(); g.arc(-12, 0, 6, 0, 7); fs(g, INK);
    } else if (name === 'speaker') {
      g.beginPath(); g.moveTo(-70, -30); g.lineTo(-30, -30); g.lineTo(20, -75); g.lineTo(20, 75); g.lineTo(-30, 30); g.lineTo(-70, 30); g.closePath(); fs(g, o.color || '#FFFFFF', L);
      const on = o.on == null ? 1 : o.on;
      for (let i = 0; i < 3; i++) { if (on * 3 <= i) break; g.beginPath(); g.arc(30, 0, 34 + i * 26, -0.7, 0.7); g.lineWidth = 9; g.strokeStyle = INK; g.stroke(); }
    } else if (name === 'warn') {
      g.beginPath(); g.moveTo(0, -88); g.lineTo(96, 76); g.lineTo(-96, 76); g.closePath(); fs(g, '#F2C14E', L);
      g.font = '900 110px ' + FONT; g.fillStyle = INK; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('!', 0, 14);
    } else if (name === 'flame') {
      g.beginPath(); g.moveTo(0, 90); g.bezierCurveTo(-80, 80, -80, 0, -40, -40); g.bezierCurveTo(-30, -10, -10, -10, -10, -20); g.bezierCurveTo(-20, -60, 10, -90, 10, -100); g.bezierCurveTo(50, -60, 80, -10, 70, 30); g.bezierCurveTo(64, 70, 40, 90, 0, 90); g.closePath(); fs(g, '#F08A3C', L);
      g.beginPath(); g.moveTo(0, 82); g.bezierCurveTo(-40, 76, -40, 30, -14, 6); g.bezierCurveTo(0, 30, 20, 20, 24, 0); g.bezierCurveTo(46, 30, 40, 76, 0, 82); g.closePath(); fs(g, '#FFD65A', 3);
    } else if (name === 'coin') {
      g.beginPath(); g.ellipse(0, 0, 70, 70, 0, 0, 7); fs(g, '#F2C14E', L); g.beginPath(); g.ellipse(0, 0, 50, 50, 0, 0, 7); g.lineWidth = 4; g.strokeStyle = '#B8892A'; g.stroke();
      if (o.text) { g.font = '900 ' + (o.textPx || 44) + 'px ' + FONT; g.fillStyle = INK; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(o.text, 0, 3); }
    } else if (name === 'headphones') {
      g.beginPath(); g.arc(0, 10, 80, Math.PI, 0); g.lineWidth = 22; g.strokeStyle = INK; g.stroke(); g.lineWidth = 12; g.strokeStyle = o.color || '#3A8594'; g.stroke();
      rr(g, -100, 0, 44, 80, 18); fs(g, o.color || '#3A8594', L); rr(g, 56, 0, 44, 80, 18); fs(g, o.color || '#3A8594', L);
    } else if (name === 'check') {
      g.beginPath(); g.arc(0, 0, 34, 0, 7); fs(g, o.color || '#3E9C5A', 4); g.beginPath(); g.moveTo(-16, 1); g.lineTo(-4, 14); g.lineTo(18, -12); g.lineWidth = 9; g.strokeStyle = '#FFFFFF'; g.stroke();
    } else if (name === 'cross') {
      g.beginPath(); g.arc(0, 0, 34, 0, 7); fs(g, o.color || RED, 4); g.beginPath(); g.moveTo(-14, -14); g.lineTo(14, 14); g.moveTo(14, -14); g.lineTo(-14, 14); g.lineWidth = 9; g.strokeStyle = '#FFFFFF'; g.stroke();
    } else if (name === 'package') {   // a parcel of paper: an envelope with a tag
      rr(g, -110, -70, 220, 140, 12); fs(g, '#F3E3C8', L); g.beginPath(); g.moveTo(-110, -66); g.lineTo(0, 10); g.lineTo(110, -66); g.lineWidth = L; g.strokeStyle = INK; g.stroke();
    } else if (name === 'file') {   // a video file: a page with a play triangle
      g.beginPath(); g.moveTo(-70, -90); g.lineTo(40, -90); g.lineTo(70, -60); g.lineTo(70, 90); g.lineTo(-70, 90); g.closePath(); fs(g, '#FFFFFF', L);
      g.beginPath(); g.moveTo(-20, -30); g.lineTo(34, 0); g.lineTo(-20, 30); g.closePath(); fs(g, o.color || '#E5675C', 4);
    } else if (name === 'button') {   // a big round button on a base, pressed by o.press 0..1
      const p = o.press || 0; rr(g, -120, 30, 240, 60, 18); fs(g, '#4A4F59', L);
      g.beginPath(); g.ellipse(0, 30 - 36 * (1 - p), 96, 34, 0, 0, Math.PI); g.lineTo(-96, 30); g.ellipse(0, 30, 96, 34, 0, Math.PI, 0, true); g.closePath(); fs(g, '#B8322C', L);
      g.beginPath(); g.ellipse(0, 30 - 36 * (1 - p), 96, 34, 0, 0, 7); fs(g, '#E5675C', L);
    }
    g.restore();
  };

  // ------------------------------------------------------------ small parts used in several chapters
  // a line card from the voice bible: number, who, the line; o.proposed, o.yes (0..1 stamp), o.dim, o.k, o.w
  MKC.lineCard = function (g, x, y, o) {
    o = o || {}; const w = o.w || 640, h = o.h || 210, s = pop(o.k);
    g.save(); g.translate(x, y); if (o.rot) g.rotate(o.rot * Math.PI / 180); g.scale(s, s); if (o.k != null && o.k < 1) g.globalAlpha *= clamp(o.k * 3, 0, 1);
    if (o.alpha != null) g.globalAlpha *= o.alpha;
    rr(g, -w / 2 + 10, -h / 2 + 12, w, h, 18); g.fillStyle = 'rgba(28,28,28,0.18)'; g.fill();
    rr(g, -w / 2, -h / 2, w, h, 18); fs(g, o.dim ? '#E9E4E8' : '#FFFFFF', 4.6);
    rr(g, -w / 2, -h / 2, 150, h, 18); g.save(); g.clip(); g.fillStyle = o.dim ? '#B9AFB6' : (o.color || PLUM); g.fillRect(-w / 2, -h / 2, 150, h); g.restore();
    g.beginPath(); g.moveTo(-w / 2 + 150, -h / 2); g.lineTo(-w / 2 + 150, h / 2); g.lineWidth = 3.4; g.strokeStyle = INK; g.stroke();
    MKC.text(g, o.n || 'L00', -w / 2 + 75, 0, { px: 46, weight: 900, color: '#FFFFFF', align: 'center' });
    MKC.text(g, o.who || '', -w / 2 + 180, -h / 2 + 46, { px: 48, weight: 900, color: o.dim ? '#8E8590' : PLUM });
    const ap = clamp(o.approved || 0, 0, 1);   // "(proposed)" turns into a green "approved" as ap goes 0..1
    if (o.proposed && ap < 1) { g.save(); g.globalAlpha *= 1 - ap; MKC.text(g, '(proposed)', w / 2 - 30, -h / 2 + 46, { px: 46, weight: 800, color: '#B07A2A', align: 'right' }); g.restore(); }
    if (ap > 0) { g.save(); g.globalAlpha *= ap; MK.chip(g, 'approved', w / 2 - 30, -h / 2 + 46, { px: 44, color: '#2F8F4E', align: 'right' }); g.restore(); }
    g.font = '800 ' + (o.px || 44) + 'px ' + FONT; let lines = MKC.wrap(g, o.line || '', w - 220);
    if (lines.length > (o.maxLines || 2)) {   // cut at a whole word, with an ellipsis
      lines = lines.slice(0, o.maxLines || 2); let l = lines[lines.length - 1];
      while (g.measureText(l + '…').width > w - 220 && l.indexOf(' ') > 0) l = l.slice(0, l.lastIndexOf(' '));
      lines[lines.length - 1] = l.replace(/[ ,.;:]+$/, '') + '…';
    }
    lines.forEach((ln, i) => { const ly = -h / 2 + (o.lineY || 110) + i * (o.px || 44) * 1.22;
      MKC.text(g, ln, -w / 2 + 180, ly, { px: o.px || 44, weight: 800, color: o.dim ? '#8E8590' : INK });
      if (o.strike > 0) { const ww = g.measureText(ln).width, k = clamp(o.strike * lines.length - i, 0, 1); if (k > 0) { g.save(); g.lineCap = 'round'; g.lineWidth = 7; g.strokeStyle = RED;
        g.beginPath(); g.moveTo(-w / 2 + 172, ly + 2); g.lineTo(-w / 2 + 172 + (ww + 16) * k, ly + 2); g.stroke(); g.restore(); } } });
    if (o.yes) { g.save(); g.translate(w / 2 - 110, h / 2 - 50); g.rotate(-0.18); const k = clamp(o.yes, 0, 1), sc = 1 + (1 - k) * 1.2; g.scale(sc, sc); g.globalAlpha *= clamp(k * 2, 0, 1);
      rr(g, -96, -42, 192, 84, 14); g.lineWidth = 8; g.strokeStyle = '#2F8F4E'; g.stroke(); MKC.text(g, 'YES', 0, 3, { px: 56, weight: 900, color: '#2F8F4E', align: 'center' }); g.restore(); }
    g.restore();
  };
  // a chip that names a sound: dim until it plays (a..b, global s), lit with a speaker beside it while it plays, then settled
  MKC.litChip = function (g, t, text, x, y, a, b, o) {
    const on = t >= a && t < b, k = t < a ? 0.32 : on ? 1 : 0.62, pp = on ? pop(clamp((t - a) / 0.3, 0, 1)) : 1;
    g.save(); g.globalAlpha *= k; g.translate(x, y); g.scale(pp, pp); const r = MK.chip(g, text, 0, 0, Object.assign({ px: 52 }, o)); g.restore();
    if (on) MKC.icon(g, 'speaker', x - r.w / 2 - 58, y, 0.36, { on: 0.4 + 0.6 * (0.5 + 0.5 * Math.sin((t - a) * 14)) });
    return r;
  };
  // a before / after pair of stills side by side, each with its chip; o.k (pop of the after), o.labels, o.w (each), o.gap
  MKC.pair = function (g, a, b, y, o) {
    o = o || {}; const w = o.w || 800, h = w * 9 / 16, gap = o.gap || 80, x0 = (1920 - 2 * w - gap) / 2 + (o.dx || 0);
    MKC.still(g, a, x0, y, w, h, Object.assign({ frame: 'photo', label: (o.labels || ['Before'])[0], labelColor: '#B5483F' }, o.a || {}));
    if (o.k == null || o.k > 0) MKC.still(g, b, x0 + w + gap, y, w, h, Object.assign({ frame: 'photo', label: (o.labels || [0, 'After'])[1], labelColor: '#2F8F4E', k: o.k }, o.b || {}));
    return { ax: x0, bx: x0 + w + gap, w, h };
  };

  window.MKC = MKC;
})();
