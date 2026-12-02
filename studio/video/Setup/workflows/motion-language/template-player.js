/* One seekable clock; media playback belongs to HyperFrames. */
(function(){
 'use strict';
 const C=RECIPE,S=C.pixelScale,P=MotionParts,$=id=>document.getElementById(id),D=C.duration;
 const captionOptions=C.captionOptions||{},drawCaptions=MotionCraft.captionRenderer($('caption'),C.captionWords,C.fps,{width:C.logicalWidth,height:C.logicalHeight,layout:C.captionLayout,reveal:captionOptions.reveal||'phrase',singleLine:captionOptions.single_line!==false,limit:captionOptions.words_per_group||C.captionGroup||4});
 document.getElementById('motion-plane').style.setProperty('--fx-accent',C.accent||'#59636E');
 const oldEffects=MotionEffects.install((C.effects||[]).filter(v=>MotionEffects.supported.includes(v.component)),C);
 const newEffects=MotionAdvanced.install((C.effects||[]).filter(v=>!MotionEffects.supported.includes(v.component)),C);
 const effects={render:(time,api)=>{oldEffects.render(time,api);newEffects.render(time,api)}};
 // Depth moments: effects ask for a softer/dimmer room and for the cutout; applied once per frame after
 // every effect so the cutout follows the same camera as the footage.
 let depth={blur:0,bright:1,sat:1,subject:0,sticker:null};
 const plate=o=>{depth.blur=Math.max(depth.blur,o.blur||0);depth.bright*=o.bright??1;depth.sat*=o.sat??1};
 const subjectOn=o=>{depth.subject=Math.max(depth.subject,o.alpha??1);if(o.sticker)depth.sticker=o.sticker};
 function applyDepth(){
  const grade=(C.look&&C.look.grade&&C.look.grade!=='none')?C.look.grade+' ':'';
  const b=$('base'),extra=(depth.bright!==1?`brightness(${depth.bright}) `:'')+(depth.sat!==1?`saturate(${depth.sat}) `:'')+(depth.blur>.05?`blur(${depth.blur*S}px)`:'');
  if(b&&extra){const cur=b.style.filter&&b.style.filter!=='none'?b.style.filter+' ':'';b.style.filter=(cur+extra).trim()}
  const sub=$('subject');if(!sub||!C.hasForeground||depth.subject<=0)return;
  sub.style.opacity=String(P.clamp(depth.subject));sub.style.transform=b?b.style.transform:'';sub.style.transformOrigin='0 0';
  let filt=grade;
  if(depth.sticker){const k=depth.sticker,o=5*S,fx=(C.face&&C.face.length?C.face[0].x*720:360)*S,fy=1100*S;
   sub.style.transform+=` translate(${fx}px,${fy}px) rotate(${k.rot}deg) scale(${k.scale}) translate(${-fx}px,${-fy}px)`;
   filt+=`drop-shadow(${o}px 0 0 #fff) drop-shadow(${-o}px 0 0 #fff) drop-shadow(0 ${o}px 0 #fff) drop-shadow(0 ${-o}px 0 #fff) drop-shadow(${6*S}px ${12*S}px ${10*S}px rgba(0,0,0,.4))`}
  sub.style.filter=filt.trim()||'none';
 }
 const ids=['eyebrow','rule','rear-title','caption','lower-third','frame-a','frame-b','frame-c','frame-preview','media-caption','editor','cursor','tutorial-copy','divider','before-label','after-label','diagram','product-title','product-label','selection','folders','folder-child','hero-word','small-claim','yt-eyebrow','yt-headline','yt-steps'];
 function alpha(id,a){if($(id))$(id).style.opacity=String(P.clamp(a))}
 function transform(id,x=0,y=0,s=1,r=0){if($(id))$(id).style.transform=`translate(${x}px,${y}px) scale(${s}) rotate(${r}deg)`}
 function video(id,x=0,y=0,s=1,a=1,r=0,round=0){const n=$(id);if(!n)return;n.style.opacity=String(P.clamp(a));n.style.transform=`translate(${x*S}px,${y*S}px) scale(${s}) rotate(${r}deg)`;n.style.borderRadius=(round*S)+'px';n.style.clipPath='none'}
 function windowVideo(id,x,y,w,h,sourceY=270,a=1,zoom=1){const visible=720/zoom,left=(720-visible)/2,s=w/visible;video(id,x-left*s,y-sourceY*s,s,a,0,0);$(id).style.clipPath=`inset(${sourceY*S}px ${left*S}px ${(1280-sourceY-h/s)*S}px ${left*S}px round ${12*S}px)`}
 function card(id,x,y,s,a=1,r=0){video('media-'+id,x,y,s,a,r,28);alpha('frame-'+id,a);transform('frame-'+id,x,y,s,r)}
 function arrival(id,q,at,kind='card',intensity=1){const v=P.motion(q,at,kind,intensity);alpha(id,v.alpha);transform(id,0,v.y,v.scale);return v}
 function title(q,until=3.3){const a=P.motion(q,0,'title',.5),out=1-P.ease((q-until)/.35);alpha('eyebrow',0);alpha('rule',0);alpha('rear-title',out*a.alpha);transform('headline',0,a.y,a.scale)}
 function escape(s){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
 function caption(time,q){
  if(!C.captions)return;
  drawCaptions(time);
 }
 function mask(time){
  if(!C.contours)return;
  const frame=Math.min(C.contours.contours.length-1,Math.max(0,Math.floor(time*30+1e-5))),points=C.contours.contours[frame];
  const outline='M'+points.map(p=>p[0]+','+p[1]).join('L')+'Z';
  $('subject-hole-path').setAttribute('d','M0 0H720V1280H0Z '+outline);
  if(['clean','story','broll'].includes(C.layout))$('rear-title').style.clipPath='url(#subject-hole)';
  if(C.layout==='motion')$('hero-plane').style.clipPath='url(#subject-hole)';
 }
 function render(time){
  const q=time*10/(C.demo?D:C.motionDuration);
  ids.forEach(id=>alpha(id,0));
  ['media-a','media-b','media-c','preview','compare','subject','subject-a','subject-b','held-frame','held-subject','transition-next'].forEach(id=>video(id,0,0,1,0));
  ['media-a','media-b','media-c'].forEach(id=>{if($(id))$(id).style.zIndex='2'});
  video('base');$('motion-bg').style.background='var(--paper)';$('motion-plane').style.color='var(--ink)';
  if($('footnote'))$('footnote').style.color='var(--ink)';$('caption').style.top='820px';$('caption').style.color='white';
  if($('base'))$('base').style.filter=(C.look&&C.look.grade&&C.look.grade!=='none')?C.look.grade:'none';
  mask(time);depth={blur:0,bright:1,sat:1,subject:0,sticker:null};
  const boil=document.getElementById('look-boil-noise');if(boil)boil.setAttribute('seed',String(1+Math.floor(time*10)%3));
  if(!C.demo&&C.layout!=='source'&&time>C.motionDuration){caption(time,q);effects.render(time,{video,windowVideo,alpha,plate,subject:subjectOn});applyDepth();return}
  switch(C.layout){
   case 'source':
    Object.entries(C.mediaSlots||{}).forEach(([id,binding])=>{if(time>=Number(binding.start||0)&&time<Number(binding.end??D)){video(id);$(id).style.objectFit='contain'}});
    break;
   case 'clean':
    title(q,3.1);caption(time,q);arrival('lower-third',q,6,'calm');alpha('lower-third',C.creatorName?P.clamp((q-6)/.3)*(1-P.ease((q-9)/.4)):0);break;
   case 'story':
    title(q,4);caption(time,q);$('caption').style.top='800px';
    if(q>5.8&&C.payoff){arrival('media-caption',q,5.8,'stamp',.3);$('media-caption').textContent=C.payoff;}
    break;
   case 'broll':{
    title(q,1.4);const timings=[1.2,1.48,1.77],places=[[35,165,.255,-5],[253,145,.295,0],[500,184,.255,5]];
    places.forEach((b,i)=>{const a=P.motion(q,timings[i],'card',.6);card(['a','b','c'][i],b[0],b[1]+a.y,b[2]*a.scale,a.alpha,b[3]);});
    const grow=P.ease((q-4.1)/.9),back=P.ease((q-7.2)/.8),s=P.lerp(.295,1,grow)*(1-back)+.295*back;
    const x=P.lerp(253,0,grow)*(1-back)+253*back,y=P.lerp(145,0,grow)*(1-back)+145*back;
    if(q>=4.1){card('b',x,y,s,1,0);video('base',0,0,1,1-P.ease((s-.45)/.2));alpha('frame-b',1-P.ease((s-.8)/.2));
     ['a','c'].forEach((id,i)=>{const b=places[i?2:0];card(id,b[0]+(i?1:-1)*grow*350,b[1],b[2],1-grow,b[3]);});}
    if(q>=8){video('base');['a','b','c'].forEach(id=>{alpha('frame-'+id,0);alpha('media-'+id,0)})}
    caption(time,q);break;
   }
   case 'tutorial':{
    $('motion-bg').style.background='#1b2228';video('base',465,840,.28,1,0,35);
    const a=arrival('editor',q,.1,'card',.65);windowVideo('preview',72,265+a.y,576,270,280,a.alpha,1+.08*P.ease((q-5)/1.5));
    arrival('tutorial-copy',q,.8,'calm');arrival('cursor',q,2,'icon',.3);
    const drag=26*P.ease((q-2.8)/.4);
    transform('cursor',3*P.ease((q-2)/.7)-drag,43*P.ease((q-2)/.7),1);
    $('moving-clip').style.transform=`translateX(${-26*P.ease((q-2.8)/.4)}px)`;
    alpha('caption-track',P.clamp((q-3.2)/.25));alpha('sound-track',P.clamp((q-4)/.25));
    $('playhead').style.transform=`translateX(${320*P.ease((q-4.5)/3.4)}px)`;
    $('footnote').style.color='#d6dbdd';break;
   }
   case 'comparison':{
    video('compare',0,0,1,1);const divide=.2+.6*P.ease((q-.7)/3.4)-.3*P.ease((q-6)/2);
    $('compare').style.clipPath=`inset(0 ${(1-divide)*100}% 0 0)`;
    alpha('divider',1);transform('divider',(divide-.5)*720);alpha('before-label',1);alpha('after-label',1);
    if(C.demo||C.comparisonLabel){$('media-caption').innerHTML=C.demo?C.titles.map(escape).join('<div></div>'):escape(C.comparisonLabel);arrival('media-caption',q,.2,'calm');$('media-caption').style.top='925px'}break;
   }
   case 'explainer':{
    video('base',440,125,.31,1,0,30);alpha('frame-a',1);transform('frame-a',440,125,.31);
    alpha('rear-title',1);$('headline').style.width='380px';$('headline').style.fontSize='66px';$('headline').style.letterSpacing='-.03em';
    alpha('diagram',1);[0,1,2].forEach(i=>{const a=P.motion(q,.7+i*1.7,'icon',.35);alpha('step-'+i,a.alpha);transform('step-'+i,0,a.y,a.scale)});
    $('connector').style.transform=`scaleY(${P.ease((q-1.2)/3.8)})`;
    alpha('packet',q>1&&q<5.5?1:0);transform('packet',0,225*P.ease((q-1.3)/3.8));break;
   }
   case 'product':{
    $('motion-bg').style.background='#20282e';video('base',0,0,1,0);
    const a=P.motion(q,.4,'card',.7),grow=P.ease((q-7.3)/1.1),s=P.lerp(.35,1,grow),x=P.lerp(234,0,grow),y=P.lerp(405,0,grow)+a.y*(1-grow);
    video('preview',x,y,s,a.alpha,-3*(1-P.ease(q/2))*(1-grow),30*(1-grow));
    alpha('frame-preview',a.alpha*(1-grow));transform('frame-preview',x,y,s,-3*(1-P.ease(q/2)));
    arrival('product-title',q,.05,'title',.25);alpha('product-title',1-P.ease((q-7)/.5));
    arrival('product-label',q,1,'calm');alpha('product-label',P.clamp(q-1)*(1-P.ease((q-7)/.5)));
    $('footnote').style.color='#d6dbdd';break;
   }
   case 'walkthrough':{
    video('base',430,420,.34,1,0,28);alpha('frame-a',1);transform('frame-a',430,420,.34);title(q,10);
    alpha('folders',1);[0,1,2,3,4].forEach(i=>{const a=P.motion(q,.3+i*.12,'card',.3);alpha('folder-'+i,a.alpha);transform('folder-'+i,0,a.y,1)});
    alpha('selection',P.clamp(q-1));transform('selection',0,-200+100*Math.min(4,Math.floor(Math.max(0,q-1)/1.7)));
    arrival('folder-child',q,2,'calm');break;
   }
   case 'youtube':{
    video('base',875,0,.5625,1);arrival('yt-headline',q,.05,'title',.2);alpha('yt-steps',1);
    [0,1,2].forEach(i=>{const a=P.motion(q,1+i*.35,'card',.35);alpha('yt-step-'+i,a.alpha);transform('yt-step-'+i,0,a.y,1)});break;
   }
   case 'motion':{
    alpha('hero-word',1);const a=P.motion(q,.05,'title',.48);transform('hero-word',0,a.y,a.scale);
    if(q>=4.8){$('hero-word').innerHTML='Let it<div><em>breathe.</em></div>';const b=P.motion(q,4.8,'calm');transform('hero-word',0,b.y,b.scale);alpha('hero-word',b.alpha)}
    else $('hero-word').innerHTML='Make it<div><em>move.</em></div>';
    $('hero-word').style.fontSize=q>=4.8?'110px':'122px';arrival('small-claim',q,6,'calm');$('small-claim').style.top='1000px';$('small-claim').style.color='white';$('small-claim').style.textShadow='0 2px 4px #0008';
    break;
   }
  }
  if(!C.demo)caption(time,q);
  effects.render(time,{video,windowVideo,alpha,plate,subject:subjectOn});applyDepth();
 }
 window.__timelines=window.__timelines||{};
 // A beat re-render plays a slice of the same timeline: absolute times, offset by C.timeOffset.
 window.__timelines['recipe']=MotionParts.mount(D,C.timeOffset?t=>render(t+C.timeOffset):render);
})();
