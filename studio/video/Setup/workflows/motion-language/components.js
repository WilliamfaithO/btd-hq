/* Seek-safe construction paths. Geometry/identity come from each creator's plan. */
(function(root){
 'use strict';
 const tracks={
  title:[[0,1.5673,-48.5,0.924],[1/30,1.2292,-25,.996],[2/30,1.075,-8.5,1],[3/30,1.0154,-2.5,1],[4/30,.9997,0,1],[.22,1,0,1]],
  icon:[[0,.4425,0,.022],[1/30,.6531,0,.384],[2/30,.8056,0,.678],[3/30,.9081,0,.878],[4/30,.9739,0,.979],[5/30,.9986,0,.993],[6/30,1.0085,0,1],[.32,1,0,1]],
  card:[[0,1,-150,0],[.035,1,-72,1],[.085,1,8,1],[.135,1,-5,1],[.23,1,1,1],[.38,1,0,1]],
  calm:[[0,1,16,0],[.18,1,3,.9],[.3,1,0,1]],
  stamp:[[0,1.45,-35,0],[.08,1.4,-32,1],[.115,.985,2,1],[.21,1,0,1]]
 };
 function path(kind,fps=30){
  if(!tracks[kind])throw Error('Unknown Motion Language path: '+kind);
  return MotionLanguage.track(tracks[kind].map(v=>({frame:v[0]*fps,values:{scale:v[1],y:v[2],alpha:v[3]}})),fps);
 }
 function value(kind,seconds){return path(kind).atSeconds(seconds)}
 function clamp(x){return Math.max(0,Math.min(1,x))}
 function ease(x){x=clamp(x);return x*x*x*(x*(x*6-15)+10)}
 function lerp(a,b,x){return a+(b-a)*x}
 function spring(seconds,{damping=.82,frequency=19.3,duration=.6}={}){
  if(seconds<=0)return 0;if(seconds>=duration)return 1;
  const z=damping,w=frequency;
  if(z>=1)return 1-Math.exp(-w*seconds)*(1+w*seconds);
  const d=Math.sqrt(1-z*z),v=w*d;
  return 1-Math.exp(-z*w*seconds)*(Math.cos(v*seconds)+z/d*Math.sin(v*seconds));
 }
 function fall(seconds,{distance=120,gravity=1800,restitution=.18}={}){
  if(!(distance>0&&gravity>0&&restitution>=0&&restitution<1))throw Error('Invalid fall parameters');
  if(seconds<=0)return-distance;
  const contact=Math.sqrt(2*distance/gravity);
  if(seconds<contact)return-distance+.5*gravity*seconds*seconds;
  const age=seconds-contact,v=Math.sqrt(2*gravity*distance)*restitution,flight=2*v/gravity;
  return age<flight?-v*age+.5*gravity*age*age:0;
 }
 function motion(t,at,kind='card',intensity=1){
  if(t<at)return {scale:1,y:0,alpha:0};
  const v=value(kind,t-at);
  return {scale:1+(v.scale-1)*intensity,y:v.y*intensity,alpha:clamp(v.alpha)};
 }
 // One clock, no accumulating state. Seek order does not change the sampled result.
 function mount(duration,render){
  const state={t:0};const tl=gsap.timeline({paused:true});
  tl.to(state,{t:duration,duration,ease:'none',onUpdate:()=>render(state.t)},0);
  render(0);window.__timelines=window.__timelines||{};window.__timelines['recipe']=tl;
  window.__recipeSample=render;return tl;
 }
 root.MotionParts=Object.freeze({path,value,motion,clamp,ease,lerp,spring,fall,mount,version:'2.0.1'});
})(globalThis);
