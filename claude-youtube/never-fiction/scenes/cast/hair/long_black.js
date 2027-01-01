// A hairstyle of our own for Beyond Engine's library: black, very long and straight, a soft wave at the ends, to the
// middle of the back, parted in the middle. Grown by the editor's own generator (src/hair-studio/originals), in the
// same way as its "Sleek middle part"; install.cjs registers it in the working copy of the editor.
//
// Millimetres round the middle of the scalp, y up, z toward the nose. The middle of the back of someone of 167 cm lies
// about 430 mm below it.
import {begin,latitude} from './head.js'
import {loose} from './grow.js'
import {parting,thickness} from './comb.js'
import {noise} from './scalp.js'
import {pack} from './pack.js'
import {TAU,lerp,smooth,bell,sq} from './math.js'
import {fromLine,faceward,hang,pile,overShoulders,hem,framing,combed,crossing,heads,strandWidth,crownEnd,temples,fair,thin,uneven,scattered,astray} from './straight.js'

const PITCH=188
export const longBlack={id:'long-black',name:'Long black',family:'straight',tags:['1b','long'],note:'Middle part, to the middle of the back, a soft wave at the ends',make(){
  const c=begin(),knots=[[0,27],[.2,50],[.8,70],[70,87.6],[177,75]],part=parting(c.head,knots),crown=crownEnd(c.head,knots,{gain:5,cross:.3})
  const thick=thickness({part,front:.8,soft:5,shape:r=>lerp(.6,1,smooth(5,45,latitude(r)))*temples(r,.5)})
  // Most of it lies behind the shoulders. Only what grows right beside the face comes forward.
  const drape=overShoulders(c.head,{split:26,rough:20,near:7,cling:10,fan:9,aside:44,glide:64,plane:.85,deep:10}),near=framing(c.head,{close:7})
  // Cut a little round and a little uneven, as hair of this length is.
  const line=hem({front:-372,back:-446,ragged:20,slice:30,every:16,drop:20,corner:10})
  // The cut knows how long a hair has become. The wave is counted from the tip, or hairs that start at different heights
  // would wave against each other.
  const cut=(p,r,s)=>{r.total=s;return line(p,r,s)}
  const pitch=l=>PITCH*(1+.1*noise(l.p[0]*.013+5,l.p[1]*.013,l.p[2]*.013)+.06*(l.v-.5)),total=r=>r.total??620
  const curl={hand:1,start:0,ridge:true,ribbon:.06,flat:.45,phase:.07,jitter:.2,tip:.9,pitch,
    radius:(r,t,s)=>{const l=r.lock??r,left=t>.02?s/t-s:900;return lerp(6.5,11.5,l.q)*smooth(lerp(210,300,l.u),30,left)},
    wave:l=>-TAU*total(l)/pitch(l)+TAU*(.55*noise(l.p[0]*.016+3,l.p[1]*.016,l.p[2]*.016)+.1*noise(l.p[0]*.05,l.p[1]*.05+3,l.p[2]*.05)),
    slip:(r,l,turns)=>-turns*(total(r)-total(l))}
  const all={side:crossing(part,.025,.45),flat:1,comb:faceward(fromLine(c,hang(crown.sweep(part),{back:.3,temple:.9}),{amount:.4}),.18),length:790,steps:96,
    lift:crown.flat(.14),bend:12,hold:(r,s)=>s>190?0:bell(s/76),clear:pile(c,{low:crown.low,rise:15,tent:17,vary:.4,sink:2}),steer:(p,r,s,L,d)=>{drape(p,r,s,L,d);near(p,r,s,L,d)},
    cut,tight:uneven(.3),tightAt:[.25,1],wander:crown.calm(6),stray:crown.calm(1.6),subtight:.3,open:.55,frizz:.12,sheet:.5,ends:.07,fly:.012,flyLift:6,ease:scattered(-.05,.2),curl}
  const batches=heads(c,all,{name:'Long',count:17100,wisps:22,mix:1,strays:60,locks:100,density:r=>thick(r)*crown.fill(r)})
  // Single long hairs that have left their locks and hang in the light just off the surface, each on a way of its own.
  batches.push(loose(c,{...all,name:'Stray hairs',count:150,locks:40,seed:91,comb:astray(all.comb,7),
    density:r=>smooth(4,40,latitude(r))*smooth(76,62,latitude(r))*smooth(6,18,r.edge)*smooth(46,10,r.p[2]),
    length:r=>lerp(430,780,r.v),clear:(r,s,L,p)=>all.clear(r,s,L,p)+lerp(1.5,15,sq(r.q))*smooth(60,330,s),
    tight:0,subtight:0,wander:0,stray:9,frizz:.5,sheet:.9,ends:.5,fly:0}))
  return pack({ctx:c,batches,shade:{part:combed(part,.45),soft:13,line:.7,strength:.8},name:'Long black',color:'#0d0b0c',accent:'#1d1817',tints:fair(.42),
    finish:{width:thin,tipFullness:84,cutTips:true,gloss:70,strandDepth:78,strandChroma:30,rootFade:1.2,guideWidth:strandWidth(88)}})
}}
