/* Complete original material, document, tracking and 3D template adapters. */
(function(root){
 'use strict';
 const P=MotionParts,E=P.ease,L=P.lerp,clamp=P.clamp;
 const three=['interface-burn'];
 const supported=[...three,'social-receipt','paper-desk','headline-highlight','frosted-ui','wall-articles','shot-transition','body-label','freeze-annotations','tracked-connectors','cutout-broll','proof-capture','flash'];
 const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const css=`.adv-host{position:absolute;inset:0;color:var(--ink);font-family:var(--body-font)}.adv-heading{position:absolute;left:48px;top:140px;width:624px;margin:0;font:700 58px/1.04 var(--display-font);letter-spacing:-.03em;text-wrap:balance}.adv-copy{position:absolute;font:400 26px/1.35 var(--body-font)}.adv-paper{position:absolute;left:48px;top:330px;width:624px;height:470px;background-color:var(--paper);border-radius:2px;transform-origin:50% 50%;background-image:var(--material-image);background-size:200% 200%;background-position:0 0}.adv-doc{position:absolute;width:624px;height:auto;transform-origin:50% 50%}.adv-mark{fill:none;stroke:var(--fx-accent);stroke-width:4;stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:1;stroke-dashoffset:1}.adv-label{position:absolute;font:700 24px/1.15 var(--body-font);padding:9px 13px;background:var(--paper);border:1px solid #a9b7ac;border-radius:5px;transform-origin:50% 100%;white-space:nowrap}.adv-note{position:absolute;left:48px;top:1160px;color:#515b54;font-size:17px}.adv-glass{position:absolute;left:70px;top:330px;width:580px;border:1px solid #ffffff55;border-radius:12px;background:#ffffff24;backdrop-filter:blur(15px);color:white;padding:23px;font-size:28px}.adv-result{position:absolute;left:70px;top:410px;width:580px;padding:18px 0;background:#ffffff20;backdrop-filter:blur(15px);border:1px solid #ffffff44;border-radius:0 0 12px 12px;transform-origin:50% 0;color:white}.adv-result p{position:relative;margin:0;padding:18px 25px;font-size:28px}.adv-result span{position:relative;z-index:2}.adv-selection{position:absolute;left:12px;top:12px;width:554px;height:70px;background:#ffffff28;border-radius:7px}.adv-ink-text{font:700 74px/1.03 var(--display-font);letter-spacing:-.03em}.adv-caption{font:400 25px/1.35 var(--body-font)}.adv-canvas{position:absolute;left:48px;top:280px;width:624px;height:620px}.adv-sample{font-size:17px;color:#515b54;position:absolute;left:48px;top:1200px}`;
 function install(events,C){
  const parent=document.getElementById('motion-plane');const style=document.createElement('style');style.textContent=css;document.head.appendChild(style);
  const A=C.advancedAssets||{},urls=A.urls||{},getRoot=id=>document.getElementById(id),instances=[];let lastAPI=null;
  const assets={};Object.entries(urls).forEach(([key,path])=>{const image=new Image();image.src=path;assets[key]=image});
  const sourceImage=()=>getRoot('__render_frame_base__')||getRoot('base');
  events.forEach((event,index)=>{
   const k=event.component;if(!supported.includes(k))throw Error('Missing working advanced component: '+k);
   const id='adv-'+index,inp=event.inputs||{},host=document.createElement('div');host.id=id;host.className='adv-host';host.style.opacity='0';parent.appendChild(host);
   if(urls.materials)host.style.setProperty('--material-image','url("'+urls.materials+'")');
   const key=n=>id+'-'+n,$=n=>getRoot(key(n)),attr=n=>'id="'+key(n)+'"';
   const div=(n,c,cls='adv-copy',style='')=>'<div '+attr(n)+' class="'+cls+'" style="'+style+'">'+c+'</div>';
   const heading=s=>'<h2 class="adv-heading">'+esc(s)+'</h2>';
   const img=(n,url,style='')=>'<img '+attr(n)+' src="'+esc(url)+'" alt="Illustrative sample asset" class="adv-doc" style="'+style+'">';
   const svg=content=>'<svg width="720" height="1280" viewBox="0 0 720 1280" style="position:absolute;inset:0" aria-hidden="true">'+content+'</svg>';
   const path=(n,d,more='')=>'<path '+attr(n)+' d="'+d+'" pathLength="1" class="adv-mark" '+more+'/>';
   let markup='',scene=null,canvas=null,ctx=null;
   if(three.includes(k)){
   }else switch(k){
    case 'social-receipt':markup=heading(inp.title||'Let the receipt speak.')+img('post',urls.post,'left:48px;top:340px;')+svg(path('highlight','M95 548Q325 544 585 548'));break;
    case 'proof-capture':markup=heading(inp.title||'Show the useful detail.')+img('article',urls.article,'left:48px;top:330px;width:520px;');break;
    case 'headline-highlight':markup=heading(inp.title||'Make the source readable.')+img('article',urls.article,'left:48px;top:310px;width:550px;')+svg('<g '+attr('marks')+' opacity=".3">'+path('a','M75 590Q310 588 550 590','stroke-width="20"')+path('b','M75 628Q310 626 550 628','stroke-width="20"')+'</g>');break;
    case 'wall-articles':markup=[0,1,2].map(j=>img('article'+j,urls.article,`left:0;top:0;width:900px;height:700px;object-fit:cover;object-position:top;transform-origin:0 0`)).join('');break;
    case 'paper-desk':markup=heading(inp.title||'Put the idea on the table.')+div('sheet','','adv-paper','left:55px;top:330px;width:600px;height:585px;padding:34px')+img('photo',urls.photo,'left:95px;top:375px;width:280px;height:498px;object-fit:cover;')+div('note','Start<br>here.','adv-ink-text','left:416px;top:545px;width:230px;position:absolute;')+svg(path('circle','M104 420C72 510 73 730 137 804C205 874 344 828 371 751C401 646 400 462 337 418C269 376 152 376 104 420'))+div('tape','','','position:absolute;left:205px;top:342px;width:150px;height:38px;background:#d8d5c5aa;transform:rotate(-7deg)');break;
    case 'frosted-ui':markup=div('query','','adv-glass')+div('panel','<div '+attr('selection')+' class="adv-selection"></div><p><span>Your recordings</span></p><p><span>Your projects</span></p><p><span>Your exports</span></p>','adv-result')+div('foot','Search your own workspace.','adv-copy','left:74px;top:760px;width:570px;color:white;font-size:23px');break;
    case 'body-label':markup=div('tag',esc(inp.text||'Your label'),'adv-label');break;
    case 'tracked-connectors':markup=div('tag',esc(inp.text||'Follow the person.'),'adv-label','left:48px;top:170px')+svg(path('connector','M220 205L330 360'));break;
    case 'freeze-annotations':markup=div('tag','Keep this moment.','adv-label','left:48px;top:170px')+div('detail','Show the detail.','adv-label','left:430px;top:900px')+svg(path('line1','M215 205L330 350')+path('line2','M505 900L525 730'));break;
    case 'shot-transition':markup='';break;
    case 'cutout-broll':markup='';break;
    case 'flash':markup=div('flash','','','position:absolute;inset:0;background:white');break;
   }
   host.innerHTML=markup;
   if(three.includes(k))scene=MotionThree.create(event,C,host);
   const alpha=(n,a)=>{if($(n))$(n).style.opacity=String(clamp(a))};
   const pose=(n,x=0,y=0,s=1,r=0)=>{if($(n))$(n).style.transform=`translate(${x}px,${y}px) scale(${s}) rotate(${r}deg)`};
   const draw=(n,p)=>{if($(n))$(n).style.strokeDashoffset=String(1-clamp(p))};
   const track=(time)=>{const t=A.tracking,frames=t?.frames||[];if(!frames.length)return{x:340,y:350,scale:1,rotation:0};return frames[Math.min(frames.length-1,Math.max(0,Math.floor(time*Number(C.fps.split('/')[0])/Number(C.fps.split('/')[1]||1))))]};
   function projectQuad(node,quad,sourceHeight=1100){
    // Unit-square homography; media and its backing share this transform.
    const [[x0,y0],[x1,y1],[x2,y2],[x3,y3]]=quad,dx1=x1-x2,dx2=x3-x2,dy1=y1-y2,dy2=y3-y2,sx=x0-x1+x2-x3,sy=y0-y1+y2-y3,den=dx1*dy2-dx2*dy1,g=den?(sx*dy2-dx2*sy)/den:0,h=den?(dx1*sy-sx*dy1)/den:0;
    const a=x1-x0+g*x1,b=y1-y0+g*y1,c=x3-x0+h*x3,d=y3-y0+h*y3;
    node.style.transform=`matrix3d(${a/900},${b/900},0,${g/900},${c/sourceHeight},${d/sourceHeight},0,${h/sourceHeight},0,0,1,0,${x0},${y0},0,1)`;
   }
   function render(time,api){
    const active=time>=event.start&&time<event.end;host.style.opacity=active?'1':'0';if(scene)scene.render(time);if(!active)return;
    const q=MotionCraft.clock(event,time,C),s=(at,d=.7)=>E((q-at)/d),demo=C.demo;
    if(demo){api.video('base',495,990,.225,1,0,8);api.alpha('caption',0)}
    if(three.includes(k)){api.video('base');return;}
    switch(k){
     case 'social-receipt':{const a=P.motion(q,.1,'card',.5);pose('post',0,a.y,a.scale,-3*(1-s(.2,1)));alpha('post',a.alpha);draw('highlight',s(2.4,.7));break;}
     case 'proof-capture':{const a=P.motion(q,.1,'card',.4),focus=s(3.3,1.3);pose('article',-20*focus,a.y-55*focus,1+.07*focus,-2*(1-s(.2,1)));alpha('article',a.alpha);break;}
     case 'headline-highlight':{const a=P.motion(q,.05,'card',.5),p=s(1,1.6),scale=1+.035*p;pose('article',-8*p,a.y-28*p,scale,-2*(1-p));alpha('article',a.alpha);
      const image=assets.article,w=image?.naturalWidth||900,h=image?.naturalHeight||1100,ratio=550/w,height=h*ratio,boxes=inp.highlight_boxes||[[70,493,650,34],[70,553,760,34]];
      boxes.slice(0,2).forEach((box,j)=>{const point=(x,y)=>[48-8*p+275+(x*ratio-275)*scale,310+a.y-28*p+height/2+(y*ratio-height/2)*scale],u=point(box[0],box[1]+box[3]*.55),v=point(box[0]+box[2],box[1]+box[3]*.55),name=j?'b':'a';$(name).setAttribute('d',`M${u[0]} ${u[1]}Q${(u[0]+v[0])/2} ${u[1]-2} ${v[0]} ${v[1]}`);$(name).style.strokeWidth=(box[3]*ratio*scale)+'px';draw(name,s(3+j*.9,.65))});break;}
     case 'wall-articles':{
      api.video('base');api.video('subject');const data=A.tracking?.wall,frame=Math.floor(time*Number(C.fps.split('/')[0])/Number(C.fps.split('/')[1]||1)),wall=data?.frames?.[Math.min(frame,data.frames.length-1)]||data?.quad||[[215,60],[625,72],[615,394],[210,382]];
      [0,1,2].forEach(j=>{const u=.02+j*.015,v=.03+j*.025,w=.90,h=.86;const at=(x,y)=>{const top=[L(wall[0][0],wall[1][0],x),L(wall[0][1],wall[1][1],x)],bot=[L(wall[3][0],wall[2][0],x),L(wall[3][1],wall[2][1],x)];return[L(top[0],bot[0],y),L(top[1],bot[1],y)]};const a=P.motion(q,.2+j*.3,'card',.2),quad=[at(u,v),at(u+w,v),at(u+w,v+h),at(u,v+h)].map(p=>[p[0],p[1]+a.y]);projectQuad($('article'+j),quad,700);alpha('article'+j,a.alpha)});break;}
     case 'paper-desk':{const a=P.motion(q,.1,'card',.6);pose('sheet',0,a.y,a.scale,-4*(1-s(.5,1)));pose('photo',0,a.y,a.scale,-4*(1-s(.5,1)));alpha('sheet',a.alpha);alpha('photo',a.alpha);alpha('note',s(1,.3));pose('tape',0,-25*(1-s(1,.2)),1+.3*(1-s(1,.2)),-7);alpha('tape',s(1,.1));draw('circle',s(2.3,1.2));break;}
     case 'frosted-ui':{api.video('base');getRoot('base').style.filter='brightness(.42) blur(5px)';$('query').textContent=(inp.query||'Find my latest project').slice(0,Math.floor(Math.max(0,q-.3)*13))+(q<2.2?'│':'');const unfold=s(2.5,.55);alpha('panel',unfold>0?1:0);$('panel').style.clipPath=`inset(0 0 ${(1-unfold)*100}% 0)`;const to=Math.min(2,Math.floor(Math.max(0,q-3.8)/1.1));pose('selection',0,70*to);alpha('foot',s(5,.4));break;}
     case 'body-label':{api.video('base');const t=track(time);$('tag').style.left=(t.x-90)+'px';$('tag').style.top=(t.y-90)+'px';pose('tag',0,0,t.scale,t.rotation);break;}
     case 'tracked-connectors':{api.video('base');const t=track(time);$('connector').setAttribute('d',`M220 205Q${L(220,t.x,.5)} ${t.y-80} ${t.x} ${t.y}`);draw('connector',s(.2,.5));break;}
     case 'freeze-annotations':{api.video('base');const hold=time>=A.freezeTime&&q<7.8;api.video('held-frame',0,0,1,hold?1:0);api.video('base',0,0,1,hold?0:1);const p=hold?s(3,.4):0;alpha('tag',p);alpha('detail',p);draw('line1',p);draw('line2',hold?s(3.5,.6):0);break;}
     case 'shot-transition':{const before=q<5,p=before?s(4.35,.65):1-s(5,.65),scale=(before?1:1.14)+1.6*p;api.video('base',360*(1-scale),485*(1-scale),scale,before?1:0);api.video('transition-next',360*(1-scale),485*(1-scale),scale,before?0:1);getRoot(before?'base':'transition-next').style.filter=`blur(${Math.sin(p*Math.PI)*3}px)`;break;}
     case 'cutout-broll':{api.windowVideo('media-a',0,0,720,1280,500,1,2);api.video('base',0,0,1,0);api.video('subject',390,700,.45,1);break;}
     case 'flash':{api.video('base');const actual=event.start+(event.end-event.start)*.5,age=time-actual;alpha('flash',age>=0&&age<1/Number(C.fps.split('/')[0])*Number(C.fps.split('/')[1]||1)? .48:0);break;}
    }
   }
   instances.push({render,event});
  });
  const render=(time,api)=>{lastAPI=api;instances.forEach(v=>v.render(time,api))};
  root.addEventListener('hf-seek',e=>{if(lastAPI)render(e.detail.time,lastAPI)});
  return {render,instances};
 }
 root.MotionAdvanced=Object.freeze({install,supported,three,version:'2.0.2'});
})(globalThis);
