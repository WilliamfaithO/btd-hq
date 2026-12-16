/* Motion Language motion: deterministic, native-frame phase paths. No independent render clock. */
(function(root,factory){const api=factory();root.MotionLanguage=api;if(typeof module==='object'&&module.exports)module.exports=api;})(globalThis,function(){
 'use strict';
 function finite(value,label){if(!Number.isFinite(value))throw Error('MotionLanguage: non-finite '+label);return value}
 function onsetFrame(seconds,fps){finite(seconds,'seconds');if(!(fps>0))throw Error('MotionLanguage: invalid fps');return Math.ceil(seconds*fps-1e-7)}
 function convertFrame(frame,sourceFPS,targetFPS){if(!(sourceFPS>0&&targetFPS>0&&Number.isFinite(sourceFPS)&&Number.isFinite(targetFPS)))throw Error('MotionLanguage: invalid cadence conversion');return finite(frame,'frame')/sourceFPS*targetFPS}
 // Shape-preserving cubic tangents. Overshoot/reversal is authored as a real knot,
 // rather than introduced accidentally by the interpolator or a running tween.
 function tangents(x,y){const n=x.length,d=Array.from({length:n-1},(_,i)=>(y[i+1]-y[i])/(x[i+1]-x[i])),m=Array(n).fill(0);if(n===2)return[d[0],d[0]];
  function edge(h0,h1,d0,d1){let v=((2*h0+h1)*d0-h0*d1)/(h0+h1);if(Math.sign(v)!==Math.sign(d0))return 0;if(Math.sign(d0)!==Math.sign(d1)&&Math.abs(v)>Math.abs(3*d0))v=3*d0;return v}
  m[0]=edge(x[1]-x[0],x[2]-x[1],d[0],d[1]);m[n-1]=edge(x[n-1]-x[n-2],x[n-2]-x[n-3],d[n-2],d[n-3]);
  for(let i=1;i<n-1;i++){if(d[i-1]*d[i]<=0){m[i]=0;continue}const h0=x[i]-x[i-1],h1=x[i+1]-x[i],w0=2*h1+h0,w1=h1+2*h0;m[i]=(w0+w1)/(w0/d[i-1]+w1/d[i])}return m}
 function track(keys,fps=60){if(keys.length<2)throw Error('MotionLanguage: at least two phase knots required');if(!(fps>0))throw Error('MotionLanguage: invalid fps');
  const names=Object.keys(keys[0].values),x=keys.map(k=>finite(k.frame,'phase frame'));if(x.some((f,i)=>i&&f<=x[i-1]))throw Error('MotionLanguage: phase frames must increase');
  const curves=Object.fromEntries(names.map(name=>{const y=keys.map(k=>finite(k.values[name],name));return[name,{y,m:tangents(x,y)}]}));
  function atFrame(frame){finite(frame,'sample frame');let i=0;while(i<x.length-2&&frame>x[i+1])i++;const h=x[i+1]-x[i],u=Math.max(0,Math.min(1,(frame-x[i])/h)),u2=u*u,u3=u2*u;
   return Object.fromEntries(names.map(name=>{const {y,m}=curves[name];return[name,(2*u3-3*u2+1)*y[i]+(u3-2*u2+u)*h*m[i]+(-2*u3+3*u2)*y[i+1]+(u3-u2)*h*m[i+1]]}))}
  return Object.freeze({atFrame,atSeconds:seconds=>atFrame(seconds*fps),fps,startFrame:x[0],endFrame:x.at(-1)})}
 function impulse(t,{at,delayFrames=1,fps=60,duration=.22,amplitude=1,cycles=1.4,damping=5}={}){const age=t-at-delayFrames/fps;if(age<0||age>=duration)return 0;const u=age/duration;return amplitude*Math.exp(-u*damping)*Math.sin(u*Math.PI*2*cycles)*(1-u)}
 // One manifest drives visual contact and the Python SFX mixer. No second cue clock.
 function actions(manifest,originSeconds=0){
  finite(originSeconds,'part origin');
  const [num,den=1]=String(manifest.fps).split('/').map(Number),fps=num/den;
  if(!(Number.isFinite(fps)&&fps>0))throw Error('MotionLanguage: invalid action fps');
  const events=new Map();
  for(const event of manifest.events){
   const {id,contact_frame:c,approach_frames:a=0,settle_frames:s=0}=event;
   if(typeof id!=='string'||!id||events.has(id)||![c,a,s].every(v=>Number.isSafeInteger(v)&&v>=0)||a>c)throw Error('MotionLanguage: invalid/duplicate action');
   events.set(id,Object.freeze({...event,start:(c-a)/fps-originSeconds,contact:c/fps-originSeconds,settled:(c+s)/fps-originSeconds}));
  }
  function get(id){if(!events.has(id))throw Error('MotionLanguage: unknown action '+id);return events.get(id)}
  function at(id,phase='contact'){if(!['start','contact','settled'].includes(phase))throw Error('MotionLanguage: invalid phase');return get(id)[phase]}
  function land(timeline,selector,id,from,contact,settled=contact,ease='power3.out'){
   const e=get(id);if(e.start===e.contact)throw Error('MotionLanguage: landing needs approach_frames');
   timeline.fromTo(selector,from,{...contact,duration:e.contact-e.start,ease,immediateRender:false},e.start);
   if(e.settled>e.contact)timeline.to(selector,{...settled,duration:e.settled-e.contact,ease:'power2.out'},e.contact);
   return e;
  }
  function textAt(id,text,seconds){finite(seconds,'text time');const e=get(id);if(seconds<e.contact)return '';if(seconds>=e.settled||e.contact===e.settled)return text;return text.slice(0,1+Math.floor((text.length-1)*(seconds-e.contact)/(e.settled-e.contact)))}
  return Object.freeze({get,at,land,textAt,fps});
 }
 return Object.freeze({version:'1.1.0',onsetFrame,convertFrame,track,impulse,actions});
});
