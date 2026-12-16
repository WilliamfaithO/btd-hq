const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const c=vm.createContext({});
for(const name of ['motion.js','components.js','craft.js'])vm.runInContext(fs.readFileSync(path.join(__dirname,'../workflows/motion-language',name),'utf8'),c);
const craft=c.MotionCraft,words=[{text:'Build',start:0,end:.3},{text:'this',start:.4,end:.7},{text:'now',start:.8,end:1.1}];
const progressive={reveal:'progressive'};
assert.equal(craft.captions(words,.1,'30000/1001',4,progressive)[0].shown,true);
assert.equal(craft.captions(words,.4,'30000/1001',4,progressive)[1].shown,false);
assert.equal(craft.captions(words,12*1001/30000,'30000/1001',4,progressive)[1].shown,true);
assert.equal(craft.captions(words,.9,30,4,progressive)[2].shown,true);
assert.equal(craft.captions(words,1.2,30).length,0);
const phrase=[{text:'A',start:.065,end:.3},{text:'whole',start:.4,end:.7},{text:'phrase.',start:.8,end:1.1},{text:'Next',start:1.2,end:1.5}];
assert.equal(craft.captions(phrase,1/30,30).length,0);
assert.deepEqual(Array.from(craft.captions(phrase,2/30,30),w=>[w.text,w.shown]),[['A',true],['whole',true],['phrase.',true]]);
assert.equal(craft.captions(phrase,.5,30,4,{reveal:'word'}).length,1);
assert.equal(craft.captions(phrase,.5,30,4,{reveal:'word'})[0].text,'whole');
const fitted=craft.captionGroups(phrase,4,{measure:text=>text.length*10,maxWidth:90});
assert(fitted.every(g=>g.map(w=>w.text).join(' ').length*10<=90));
assert.deepEqual(Array.from(fitted.flat(),w=>w.text),phrase.map(w=>w.text));
const firstPhrase=craft.captions(phrase,.1,30);craft.captions(phrase,1.25,30);craft.captions(phrase,0,30);assert.deepEqual(craft.captions(phrase,.1,30),firstPhrase);
const roundedClock=[{text:'Native',start:1/30,end:.2},{text:'phrase',start:.25,end:.5}];
assert.equal(craft.captions(roundedClock,0,30).length,0);
assert.equal(craft.captions(roundedClock,Number((1/30).toFixed(7)),30).filter(w=>w.shown).length,2);
const long={start:0,end:20,inputs:{}},short={start:0,end:4,inputs:{}};
assert.equal(craft.clock(long,.2,{pace:'snappy'}),craft.clock(short,.2,{pace:'snappy'}));
assert(craft.clock(long,.2,{pace:'snappy'})>craft.clock(long,.2,{pace:'relaxed'}));
const anchored={start:0,end:5,clock_anchors:[{at:1,phase:1},{at:2,phase:3},{at:3,phase:6}]};
assert(craft.clock(anchored,.9,{})<1);assert.equal(craft.clock(anchored,1,{}),1);
assert(craft.clock(anchored,1.2,{})<3);assert.equal(craft.clock(anchored,2,{}),3);
const before=craft.clock(anchored,2.1,{});craft.clock(anchored,0,{});craft.clock(anchored,4,{});assert.equal(craft.clock(anchored,2.1,{}),before);
assert.equal(craft.arrival(-1,0).alpha,0);
// Durations in the catalog are authoring guidance. Verify the clock mapping
// used to translate a local phase span into elapsed seconds before release.
const authored={start:1,end:10,inputs:{active_seconds:2,hold_phase:8}};
assert.equal(craft.clock(authored,1.5,{}),2);
assert.equal(craft.clock(authored,2,{}),4);
assert.equal(craft.clock(authored,4,{}),8);
// Anchored transitions happen early, then hold near the next target. A word
// naming a phase is not automatically the contact time for an earlier threshold.
assert(craft.clock(anchored,1.14,{})>2.99);
assert.equal(craft.clock(anchored,4,{}),6);
assert.equal(craft.clock(anchored,4.99,{}),6);
console.log('Phrase-at-once default, first native onset, measured groups, optional progressive/word modes and independent seekable action clocks PASS');
// Camera menu: gentle by default, no overshoot or rebound, centered on the measured face,
// stepped pushes land each level on its word, and the frame edge never shows.
{
 const C={logicalWidth:720,logicalHeight:1280},push={start:2,end:6,inputs:{}};
 let last=1;
 for(let t=2;t<=5.99;t+=1/60){const cam=craft.camera(push,t,C);assert(cam.scale>=last-1e-9,'push never pulls back mid-thought');assert(cam.scale<=1.06+1e-9,'push never overshoots');assert(cam.x<=1e-9&&cam.x>=720*(1-cam.scale)-1e-9&&cam.y<=1e-9&&cam.y>=1280*(1-cam.scale)-1e-9,'edges stay covered');last=cam.scale}
 assert(craft.camera(push,2.6,C).scale>1.059,'gentle push arrives in about 0.6s');assert.equal(craft.camera(push,5.9,C).scale,1.06);
 assert(craft.camera({start:0,end:2,inputs:{move:'zoom'}},.18,C).scale>1.199,'quick tight zoom arrives fast');
 // Subtle reframe and snap zoom are instant changes of framing: no visible movement.
 assert.equal(craft.camera({start:0,end:2,inputs:{move:'reframe'}},0,C).scale,1.06);assert.equal(craft.camera({start:0,end:2,inputs:{move:'reframe'}},1.5,C).scale,1.06);
 assert.equal(craft.camera({start:0,end:2,inputs:{move:'snap'}},0,C).scale,1.25);
 // Slide over: a smooth sideways move with a slight zoom; the face ends off center on the chosen side, edges covered.
 {const sl={start:0,end:3,inputs:{move:'slide'}},sr={start:0,end:3,inputs:{move:'slide',side:'right'}};
  const l=craft.camera(sl,2,C),r=craft.camera(sr,2,C),mid=craft.camera(sl,.2,C);
  assert(Math.abs(l.scale-1.22)<1e-6&&l.x+.5*720*l.scale<330,'slide left puts the speaker left of center');assert(r.x+.5*720*r.scale>390,'slide right puts the speaker right of center');
  assert(mid.scale>1&&mid.scale<1.22,'the slide moves smoothly');assert(l.x>=720*(1-l.scale)-1e-9&&l.x<=1e-9,'slide keeps the edges covered')}
 // Pull-back reveal: starts close, holds, eases out to the normal framing.
 {const pb={start:0,end:3,inputs:{move:'pullback'}};assert.equal(craft.camera(pb,0,C).scale,1.3);assert.equal(craft.camera(pb,.39,C).scale,1.3);
  let pv=1.31;for(let t=.4;t<=2.99;t+=1/60){const v=craft.camera(pb,t,C).scale;assert(v<=pv+1e-9,'pull-back only moves out');pv=v}
  assert(craft.camera(pb,1.95,C).scale<1.001,'pull-back reaches the normal framing')}
 // Centered: a face measured left of center ends up at the frame's center.
 const F={...C,face:[{t:1,x:.42,y:.36}]},z={start:0,end:2,inputs:{move:'zoom'}},cz=craft.camera(z,1.5,F);
 assert(Math.abs(cz.x+.42*720*cz.scale-360)<1e-6,'the face is centered horizontally');
 const off={...C,face:[{t:1,x:.9,y:.36}]},co=craft.camera(z,1.5,off);assert(co.x>=720*(1-co.scale)-1e-9,'centering is clamped at the edge');
 const st={start:1,end:5,inputs:{move:'step',step_times:[2,3]}};
 assert(Math.abs(craft.camera(st,1.9,C).scale-1.06)<1e-6&&Math.abs(craft.camera(st,2.9,C).scale-1.12)<1e-6&&Math.abs(craft.camera(st,4,C).scale-1.18)<1e-6,'each step lands on its word');
 let prev=1;for(let t=1;t<4.99;t+=1/60){const v=craft.camera(st,t,C).scale;assert(v>=prev-1e-9,'stepped push only moves in');prev=v}
 const a={start:0,end:2,inputs:{move:'push'}},b={start:2,end:4,inputs:{move:'zoom'},_prev:a};
 assert(Math.abs(craft.camera(b,2,C).scale-craft.camera(a,1.999,C).scale)<1e-6,'a joined move continues from the previous framing');
 assert(craft.camera(b,3.9,C).scale>1.19,'then reaches its own framing');
 const cut={start:0,end:3,inputs:{move:'cut'}};assert.equal(craft.camera(cut,0,C).scale,1.1);
 const creep={start:0,end:4,inputs:{move:'creep'}};assert(craft.camera(creep,1,C).scale<craft.camera(creep,3,C).scale);assert(craft.camera(creep,2,C).scale<1.14);
 const back={start:0,end:3,inputs:{out:'ease'}};assert(craft.camera(back,2.999,C).scale<1.01,'ease out returns before the end');
 const edge={start:0,end:2,inputs:{move:'reframe',shift:[-.7,0]}};const e=craft.camera(edge,1.9,C);assert(e.x>=720*(1-e.scale)-1e-9,'reframe shift is clamped');
 assert.throws(()=>craft.camera({start:0,end:1,inputs:{move:'whip'}},.5,C));
}
console.log('camera ok');
