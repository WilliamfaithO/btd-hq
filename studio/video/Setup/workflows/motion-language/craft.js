/* Word-triggered craft primitives. One native clock; creator identity stays in the plan. */
(function(root){
 'use strict';
 const fps=value=>{const [n,d=1]=String(value||30).split('/').map(Number);return n/d};
 const onset=(seconds,rate)=>Math.ceil(Number(seconds)*fps(rate)-1e-7)/fps(rate);
 function captionGroups(words,limit=4,options={}){
  if(!Number.isInteger(limit)||limit<1)throw Error('Caption group size must be a positive integer.');
  if(options.reveal==='word')limit=1;
  const groups=[];let group=[];
  for(const w of words||[]){
   const joined=[...group,w].map(v=>v.text).join(' ');
   if(group.length&&(group.length>=limit||w.start-group.at(-1).end>.4||/[.!?;:,]["')\]]*$/.test(group.at(-1).text)||(options.measure&&options.maxWidth&&options.measure(joined)>options.maxWidth))){groups.push(group);group=[]}
   group.push(w);
  }
  if(group.length)groups.push(group);
  return groups;
 }
 function captions(words,time,rate,limit=4,options={}){
  const reveal=options.reveal||'phrase',groups=options.groups||captionGroups(words,limit,options);
  if(!['phrase','progressive','word'].includes(reveal))throw Error('Unknown caption reveal mode.');
  const current=groups.find((g,i)=>{
   const next=groups[i+1],last=g.at(-1),end=next&&next[0].start-last.end<=.4?onset(next[0].start,rate):onset(last.end,rate);
   return time+1e-6>=onset(g[0].start,rate)&&time<end-1e-6;
  });
  return (current||[]).map(w=>({text:w.text,shown:reveal!=='progressive'||time+1e-6>=onset(w.start,rate),active:time+1e-6>=onset(w.start,rate)&&time<w.end}));
 }
 function captionRenderer(node,words,rate,options={}){
  const layout=options.layout||{},width=options.width||720,height=options.height||1280;
  const reveal=options.reveal||'phrase',singleLine=options.singleLine!==false,limit=options.limit||4;
  const measureContext=document.createElement('canvas').getContext('2d');let cacheKey='',groups=[];
  // Request the face while the initial caption is empty, before the framework
  // waits for fonts and captures its first spoken frame (also for single words).
  if(document.fonts){const css=getComputedStyle(node);document.fonts.load(css.fontStyle+' '+css.fontWeight+' '+css.fontSize+' '+css.fontFamily,(words||[]).map(w=>w.text).join(' ')).catch(error=>console.error('Caption font could not load:',error));}
  function escape(s){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
  function draw(time){
   const size=(layout.font_size||.0625)*Math.min(width,height),lane=(layout.width||.86)*width;
   Object.assign(node.style,{left:(((layout.x??.5)-(layout.width||.86)/2)*width)+'px',top:((layout.y??.64)*height)+'px',bottom:'auto',width:lane+'px',height:'auto',fontSize:size+'px',color:layout.color||'#FFFFFF',textAlign:layout.align||'center',whiteSpace:singleLine?'nowrap':'normal'});
   const css=getComputedStyle(node),key=[css.fontFamily,css.fontWeight,css.fontStyle,css.letterSpacing,size,lane,limit,reveal,singleLine,document.fonts?.status].join('|');
   if(key!==cacheKey){
    measureContext.font=css.fontStyle+' '+css.fontWeight+' '+size+'px '+css.fontFamily;
    const spacing=parseFloat(css.letterSpacing)||0;
    if('letterSpacing' in measureContext)measureContext.letterSpacing=spacing+'px';
    const measure=text=>measureContext.measureText(text).width+('letterSpacing' in measureContext?0:Math.max(0,text.length-1)*spacing);
    groups=captionGroups(words,limit,{reveal,measure:singleLine?measure:null,maxWidth:lane-3});cacheKey=key;
   }
   const tokens=captions(words,time,rate,limit,{reveal,groups});
   node.innerHTML=tokens.map(w=>'<span style="display:inline-block;white-space:pre;opacity:'+(w.shown?1:0)+'">'+escape(w.text)+'</span>').join(' ');
   // Split phrases at the measured width first. A single unbreakable word can
   // still need a smaller size; preserve its complete spelling and one line.
   if(singleLine&&node.scrollWidth>node.clientWidth){
    let fitted=size;
    for(let i=0;i<3&&node.scrollWidth>node.clientWidth;i++){fitted*=Math.max(0,(node.clientWidth-2)/node.scrollWidth);node.style.fontSize=fitted+'px';}
   }
   node.style.opacity=tokens.length?'1':'0';
   node.dataset.captionText=tokens.map(w=>w.text).join(' ');node.dataset.captionReveal=reveal;
   return tokens;
  }
  return draw;
 }
 function clock(event,time,C){
  const points=event.clock_anchors;
  if(points?.length){
   const knots=[{at:event.start,phase:0},...points];
   for(let i=1;i<knots.length;i++)if(time<knots[i].at-1e-8){const a=knots[i-1],b=knots[i],span=b.at-a.at,attack=Math.min(span,C.pace==='relaxed'?.2:.133);return a.phase+Math.max(0,b.phase-a.phase-1e-6)*Math.max(0,Math.min(1,(time-a.at)/attack))}
   return knots.at(-1).phase;
  }
  const age=Math.max(0,time-event.start),hold=event.inputs?.hold_phase??8;
  const active=event.inputs?.active_seconds??(C.pace==='relaxed'?2.4:1.6);
  const exit=Math.min(.12,(event.end-event.start)/5),release=event.end-exit;
  if(time>=release)return hold+(10-hold)*MotionParts.ease((time-release)/exit);
  return Math.min(hold,hold*age/active);
 }
 function arrival(time,at,kind='title',pace='snappy',intensity=1){
  const age=time-at;if(age<0)return {scale:1,y:0,alpha:0};
  return MotionParts.motion(age*(pace==='relaxed'?.9:1.4),0,kind,intensity);
 }
 // Natural camera on the creator's footage, in real seconds (not the effect phase clock).
 // Camera words (Setup/references/camera-words.md): reframe (subtle reframe: an instant cut to a
 // slightly closer or shifted framing, no visible movement), snap (snap zoom: instant 1.25), creep
 // (slow creep across a build, then cut back), push (push in: eased 1.06), slide (slide over: a
 // smooth sideways move with a slight zoom that opens room for a graphic), pullback (pull-back
 // reveal: starts close, holds, eases out to normal), cut (wide-close switch: instant 1.1), step
 // (stepped push: in, in again, in again on words) and zoom (quick eased 1.2). Every move centers the measured face
 // horizontally (C.face samples, else the frame center), eases out with no overshoot or rebound,
 // holds through the thought and cuts back at the end (out:'ease' returns smoothly). A move that
 // starts where the previous one ends (event._prev) continues from that framing. Translation is
 // clamped so the frame edges never show.
 const CAMERA={reframe:{scale:1.06,in:0},snap:{scale:1.25,in:0},push:{scale:1.06,in:.6},step:{scale:1.06,in:.18},zoom:{scale:1.2,in:.18},creep:{scale:1.14,in:null},cut:{scale:1.1,in:0},slide:{scale:1.22,in:.5,shift:.11},pullback:{scale:1.3,in:1.5,hold:.4}};
 const LEVELS=[1.06,1.12,1.18];
 function faceAt(event,C){
  if(event._face)return event._face;
  const W=C.logicalWidth||720,H=C.logicalHeight||1280,inp=event.inputs||{};
  let f=inp.focus?[inp.focus[0]*W,inp.focus[1]*H]:null;
  if(!f){
   const near=(C.face||[]).filter(v=>v.t>=event.start-.25&&v.t<=event.end+.25),all=near.length?near:(C.face||[]);
   const mid=a=>{const b=[...a].sort((x,y)=>x-y);return b[Math.floor(b.length/2)]};
   f=all.length?[mid(all.map(v=>v.x))*W,mid(all.map(v=>v.y))*H]:[W/2,H*.36];
  }
  return event._face=f;
 }
 function target(scale,focus,shift,W,H){
  // Center the face horizontally; keep its height. Clamp so no edge shows.
  const x=W/2-focus[0]*scale+shift[0]*W,y=focus[1]*(1-scale)+shift[1]*H;
  return {scale,x:Math.min(0,Math.max(W*(1-scale),x)),y:Math.min(0,Math.max(H*(1-scale),y))};
 }
 function camera(event,time,C){
  const inp=event.inputs||{},move=inp.move||'push',preset=CAMERA[move];
  if(!preset)throw Error('Camera move must be reframe, snap, push, step, zoom, creep, cut, slide or pullback.');
  const W=C.logicalWidth||720,H=C.logicalHeight||1280,length=Math.max(1e-6,event.end-event.start);
  const focus=faceAt(event,C),shift=inp.shift||(move==='slide'?[(inp.side==='right'?1:-1)*preset.shift,0]:[0,0]);
  const from=event._prev?camera(event._prev,event._prev.end-1e-6,C):{scale:1,x:0,y:0};
  const ease4=x=>1-Math.pow(1-Math.max(0,Math.min(1,x)),4);
  const outSeconds=inp.out==='ease'?Math.min(length/3,Math.max(.05,Number(inp.out_seconds??.22))):0;
  const out=outSeconds?Math.max(0,Math.min(1,(time-(event.end-outSeconds))/outSeconds)):0;
  const back=out?MotionParts.ease(out):0,age=Math.max(0,time-event.start);
  const blend=(a,b,p)=>({scale:a.scale+(b.scale-a.scale)*p,x:a.x+(b.x-a.x)*p,y:a.y+(b.y-a.y)*p});
  let state;
  if(move==='step'){
   const levels=(inp.levels||LEVELS).map(v=>Math.min(1.4,Math.max(1,Number(v)))),times=[event.start,...(inp.step_times||[])];
   const inS=Math.max(.05,Number(inp.in_seconds??preset.in));state=from;
   levels.forEach((level,j)=>{if(j<times.length)state=blend(state,target(level,focus,shift,W,H),ease4((time-times[j])/inS))});
  }else if(move==='pullback'){
   // Start close (instant), hold, then ease out to the normal framing; nothing to cut back afterwards.
   const scale=Math.min(1.4,Math.max(1,Number(inp.scale??preset.scale))),hold=Math.max(0,Number(inp.hold_seconds??preset.hold));
   const outS=Math.max(.2,Math.min(Math.max(.2,length-hold),Number(inp.in_seconds??preset.in)));
   state=blend(target(scale,focus,shift,W,H),{scale:1,x:0,y:0},MotionParts.ease(Math.max(0,Math.min(1,(age-hold)/outS))));
  }else{
   const scale=Math.min(1.4,Math.max(1,Number(inp.scale??preset.scale)));
   const inSeconds=Math.min(length,Math.max(0,Number(inp.in_seconds??(preset.in===null?length:preset.in))));
   const x=inSeconds?Math.min(1,age/inSeconds):1;
   state=blend(from,target(scale,focus,shift,W,H),move==='creep'?MotionParts.ease(x):ease4(x));
  }
  const s=state.scale+(1-state.scale)*back;
  const clampX=v=>Math.min(0,Math.max(W*(1-s),v)),clampY=v=>Math.min(0,Math.max(H*(1-s),v));
  return {scale:s,x:clampX(state.x*(1-back)),y:clampY(state.y*(1-back)),progress:1-back};
 }
 root.MotionCraft=Object.freeze({fps,onset,captionGroups,captions,captionRenderer,clock,arrival,camera,CAMERA,version:'3.4.0'});
})(globalThis);
