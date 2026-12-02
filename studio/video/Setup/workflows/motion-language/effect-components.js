/* Original editable effect components. One supplied clock; no media playback ownership. */
(function(root){
 'use strict';
 const P=MotionParts,E=P.ease,L=P.lerp,clamp=P.clamp;
 const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const supported=['scene','depth','notification-stack','before-after-slider','ranking-bars','day-counter','versus','stat-chart','screen-zoom','timeline','one-take','crt','editorial-type','swiss-grid','blueprint','rear-type','face-reframe','checklist','odometer','comment','icons','interface-reveal','title','stack','prompt','edit-timeline','chips','stamp','note','swatches','meter','pile','follow','frame-break','subject-copies','media-grid','cutout-interface','subject-light','subject-plate'];
 const css=`
 .fx-host{position:absolute;inset:0;color:var(--ink);font-family:var(--body-font)}
 .fx-host.on-footage{color:var(--on-footage,#fff);text-shadow:0 2px 3px rgba(0,0,0,.55),0 8px 22px rgba(0,0,0,.35)}
 .fx-host.on-footage .fx-small{color:inherit;opacity:.85}
 .fx-host.on-footage .fx-row{border-bottom-color:rgba(255,255,255,.35)}
 .fx-stage{position:absolute;left:48px;top:155px;width:624px;height:620px;transform-origin:50% 50%}
 .fx-stage h2{font:700 58px/1.05 var(--display-font);letter-spacing:-.03em;margin:0 0 36px;text-wrap:balance}
 .fx-stage p{font-size:24px;line-height:1.35;margin:12px 0;max-width:35ch}
 .fx-item{position:absolute;transform-origin:50% 50%;will-change:transform,opacity}
 .fx-small{font:400 20px/1.35 var(--body-font);color:#535b60}
 .fx-number{font:700 130px/1 var(--display-font);letter-spacing:-.025em;font-variant-numeric:tabular-nums}
 .fx-row{position:absolute;left:0;width:624px;height:100px;border-bottom:1px solid #c8ceca;padding:20px 0;font-size:40px;font-weight:700}
 .fx-check{display:inline-block;width:32px;height:32px;vertical-align:middle;margin-right:23px}
 .fx-check path{fill:none;stroke:currentColor;stroke-width:3;stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:1;stroke-dashoffset:1}
 .fx-paper{background:var(--paper);border:1px solid #b9c2bc;border-radius:10px;padding:22px 26px}
 .fx-digits{display:flex;align-items:baseline;font:700 132px/1 var(--display-font);font-variant-numeric:tabular-nums;letter-spacing:-.02em;height:150px;overflow:hidden}
 .fx-column{display:block;position:relative;width:.64em;height:1em;overflow:hidden}
 .fx-column i{position:absolute;left:0;top:0;font-style:normal;display:block;width:100%;text-align:center;height:1em}
 .fx-grid{display:grid;grid-template-columns:repeat(6,1fr);gap:10px;margin-top:40px}
 .fx-day{height:55px;border:1px solid #b6c0ba;border-radius:4px;display:flex;align-items:center;justify-content:center;font-size:17px;position:relative}
 .fx-day svg{position:absolute;inset:13px 24px;width:30px;height:30px;background:var(--paper)}
 .fx-notify{width:624px;height:112px;border:1px solid #b6c0ba;border-radius:10px;padding:19px 24px;background:var(--paper);transform-origin:50% 0}
 .fx-notify strong{display:block;font-size:24px}.fx-notify span{font-size:19px;color:#535b60}
 .fx-tile{padding:20px 25px;background:var(--paper);border:1px solid #b6c0ba;border-radius:8px;font:700 37px/1.1 var(--display-font);position:absolute;min-width:180px;text-align:center}
 .fx-bar-value{font-variant-numeric:tabular-nums;font-size:25px;fill:currentColor}
 .fx-illustrative{position:absolute;left:48px;top:1200px;font-size:17px;color:#535b60}
 .fx-pointer{position:absolute;width:25px;height:32px;transform-origin:4px 4px}
 .fx-rule{stroke:currentColor;fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
 .fx-piece{position:absolute;left:0;top:0;transform-origin:50% 50%;will-change:transform,opacity;text-align:center;white-space:nowrap}
 .fx-piece .fx-emoji{display:block;line-height:1;font-family:'Apple Color Emoji','Segoe UI Emoji','Noto Color Emoji',sans-serif}
 .fx-piece .fx-label{display:block;margin-top:10px;font:700 30px/1.1 var(--display-font)}
 .fx-piece.fx-text{font:800 64px/1.02 var(--display-font);letter-spacing:-.02em}
 .fx-piece img{display:block;width:100%;height:100%;object-fit:cover;border-radius:14px;box-shadow:0 14px 40px rgba(0,0,0,.35)}
 .fx-window{background:var(--paper,#fff);color:var(--ink,#16181b);border-radius:16px;box-shadow:0 18px 50px rgba(0,0,0,.4);overflow:hidden;text-shadow:none;text-align:left;white-space:normal}
 .fx-window .fx-bar{height:38px;display:flex;align-items:center;gap:7px;padding:0 14px;background:rgba(0,0,0,.06);font:700 20px/1 var(--body-font)}
 .fx-window .fx-bar i{width:11px;height:11px;border-radius:50%;background:#c9cfd3;display:inline-block}
 .fx-window .fx-bar span{margin-left:8px}
 .fx-window .fx-body{padding:16px 20px;font:700 30px/1.25 var(--body-font)}
 .fx-window .fx-body img{border-radius:8px;box-shadow:none}
 .fx-card{background:var(--paper,#fff);color:var(--ink,#16181b);border-radius:18px;padding:20px 28px;font:800 40px/1.1 var(--display-font);box-shadow:0 14px 40px rgba(0,0,0,.35);text-shadow:none;white-space:normal}
 .fx-piece svg path{fill:none;stroke:var(--fx-accent);stroke-linecap:round;stroke-linejoin:round}
 .fx-host.look-glass .fx-card,.fx-host.look-glass .fx-window{background:rgba(255,255,255,.72);backdrop-filter:blur(22px) saturate(1.6);-webkit-backdrop-filter:blur(22px) saturate(1.6);border:1px solid rgba(255,255,255,.65);border-radius:24px;box-shadow:0 20px 50px rgba(0,0,0,.22);color:#1d1d1f}
 .fx-host.look-glass .fx-window .fx-bar{background:transparent;border-bottom:1px solid rgba(0,0,0,.08)}
 .fx-host.look-glass .fx-window .fx-bar i:nth-child(1){background:#ff5f57}.fx-host.look-glass .fx-window .fx-bar i:nth-child(2){background:#febc2e}.fx-host.look-glass .fx-window .fx-bar i:nth-child(3){background:#28c840}
 .fx-host.look-paper .fx-card,.fx-host.look-paper .fx-window{background:var(--paper,#fffdf6);color:var(--ink,#222);border-radius:4px;box-shadow:0 6px 0 rgba(0,0,0,.06),0 14px 30px rgba(0,0,0,.28);font-family:var(--hand-font)}
 .fx-host.look-paper .fx-window .fx-bar{background:transparent;border-bottom:2px dashed rgba(0,0,0,.25);font-family:var(--hand-font);font-size:24px}
 .fx-host.look-paper .fx-window .fx-bar i{display:none}
 .fx-host.look-dark .fx-card,.fx-host.look-dark .fx-window{background:rgba(10,12,18,.88);color:#e8edf5;border:1px solid rgba(255,255,255,.12);border-radius:14px;box-shadow:0 0 0 1px rgba(0,0,0,.4),0 18px 50px rgba(0,0,0,.55),0 0 28px color-mix(in srgb,var(--fx-accent) 35%,transparent)}
 .fx-host.look-dark .fx-window .fx-bar{background:rgba(255,255,255,.04);color:#9aa4b2;font-family:var(--mono-font)}
 .fx-host.look-dark .fx-window .fx-body{font-family:var(--mono-font);color:var(--fx-accent)}
 .fx-host.look-soft .fx-card,.fx-host.look-soft .fx-window{background:var(--paper,#fbefe9);color:var(--ink,#4a2c2a);border-radius:28px;box-shadow:0 14px 40px rgba(90,40,30,.22)}
 .fx-host.look-soft .fx-window .fx-bar{background:transparent}.fx-host.look-soft .fx-window .fx-bar i{background:var(--fx-accent);opacity:.5}
 .fx-host.look-none .fx-card,.fx-host.look-none .fx-window{background:none;box-shadow:none;border:0;color:inherit}
 .fx-backdrop{position:absolute;left:0;top:0;width:720px;height:1280px;opacity:0}
 .fx-piece.mat-paper,.fx-piece.mat-scrap,.fx-piece.mat-lined{background:#fbf7ee;color:#1f1f1f;text-shadow:none;border-radius:2px;box-shadow:0 16px 26px rgba(0,0,0,.3);font-family:var(--hand-font)}
 .fx-piece.mat-scrap,.fx-piece.mat-lined{clip-path:polygon(0 3%,6% 0,14% 2%,22% 0,31% 2%,40% 0,52% 2%,61% 0,70% 2%,80% 0,90% 2%,100% 1%,99% 22%,100% 46%,98% 70%,100% 97%,88% 100%,76% 98%,63% 100%,50% 98%,38% 100%,25% 98%,12% 100%,0 98%,2% 74%,0 50%,2% 26%)}
 .fx-piece.mat-lined{background:#fbf9f2 repeating-linear-gradient(180deg,transparent 0 46px,rgba(80,130,200,.35) 46px 48px)}
 .fx-piece.mat-tape{background:rgba(240,228,190,.85);box-shadow:0 2px 4px rgba(0,0,0,.15);clip-path:polygon(2% 0,98% 4%,100% 50%,97% 100%,3% 96%,0 50%)}
 .fx-piece.mat-glass{background:linear-gradient(180deg,rgba(255,255,255,.5),rgba(255,255,255,.28) 55%,rgba(255,255,255,.38));backdrop-filter:blur(5px) saturate(1.15) brightness(1.12);color:#1d1d1f;text-shadow:none;border-radius:999px;box-shadow:inset 0 1.5px 0 rgba(255,255,255,.95),inset 0 -1px 0 rgba(255,255,255,.35),0 14px 34px rgba(0,0,0,.22)}
 .fx-piece.mat-glass-dark{background:linear-gradient(180deg,rgba(40,40,46,.55),rgba(18,18,22,.62));backdrop-filter:blur(18px) saturate(1.3);color:#fff;text-shadow:none;border-radius:999px;box-shadow:inset 0 1px 0 rgba(255,255,255,.35),inset 0 0 0 1px rgba(255,255,255,.1),0 24px 60px rgba(0,0,0,.4)}
 .fx-piece.fx-window.mat-glass,.fx-piece.fx-window.mat-glass-dark{border-radius:34px}
 .fx-piece.mat-soft{background:rgba(255,246,238,.9);color:#5a2e2a;text-shadow:none;border-radius:28px;box-shadow:0 18px 44px rgba(90,40,30,.28)}
 .fx-piece.mat-none{background:none;box-shadow:none;border:0}
 .fx-host.on-footage .fx-piece svg path{stroke:var(--on-footage-accent,currentColor);filter:drop-shadow(0 2px 3px rgba(0,0,0,.5))}
 `;
 function install(events,C){
  const style=document.createElement('style');style.textContent=css;document.head.appendChild(style);
  const parent=document.getElementById('motion-plane');
  // Back-to-back camera moves (gap up to 0.12s) join: the first holds until the second starts,
  // and the second continues from its framing. No one-frame snap back to the wide shot.
  const cams=events.filter(e=>e.component==='face-reframe').sort((a,b)=>a.start-b.start);
  cams.forEach((e,i)=>{const next=cams[i+1];if(next&&next.start>=e.end-1e-6&&next.start-e.end<=.12){e.end=next.start;next._prev=e}});
  const instances=events.map((event,i)=>{
   if(!supported.includes(event.component))throw Error('No component: '+event.component);
   const id='effect-'+i,host=document.createElement('div');host.id=id;host.className='fx-host'+(C.layout==='source'?' on-footage':'')+' look-'+((C.look&&C.look.surface)||'card');host.style.opacity='0';parent.appendChild(host);
   const inp=event.inputs||{},prefix=n=>id+'-'+n;
   const digitsCount=event.component==='day-counter'?2:Math.max(3,Math.min(6,String(Math.ceil(Math.max(999,...(inp.values||[])))).length));
   const n=name=>document.getElementById(prefix(name));
   const idAttr=name=>'id="'+prefix(name)+'"';
   const g=(name,content,attrs='')=>'<g '+idAttr(name)+' '+attrs+'>'+content+'</g>';
   const div=(name,content,cls='fx-item',attrs='')=>'<div '+idAttr(name)+' class="'+cls+'" '+attrs+'>'+content+'</div>';
   const words=inp.labels||['Record','Shape','Share'];
   const svg=content=>'<svg viewBox="0 0 624 520" width="624" height="520" aria-hidden="true">'+content+'</svg>';
   const line=(x1,y1,x2,y2,attrs='')=>`<path d="M${x1} ${y1}L${x2} ${y2}" class="fx-rule" ${attrs}/>`;
   const check=name=>`<svg class="fx-check" viewBox="0 0 36 36"><path ${idAttr(name)} pathLength="1" d="M5 18L14 27L31 7"/></svg>`;
   const pointer='<svg viewBox="0 0 26 32"><path d="M2 2L23 19L13 20L9 29Z" fill="white" stroke="currentColor" stroke-width="1.5"/></svg>';
   const figures=name=>div(name,Array.from({length:digitsCount},(_,j)=>`<span class="fx-column"><i ${idAttr(name+'-'+j+'a')} data-layout-allow-occlusion="true" data-layout-allow-overlap="true">0</i><i ${idAttr(name+'-'+j+'b')} data-layout-allow-occlusion="true" data-layout-allow-overlap="true">1</i></span>`).join(''),'fx-digits',digitsCount>4?'style="font-size:88px"':'');
   const heading=text=>'<h2>'+esc(text)+'</h2>';
   const text=(name,value,x,y,size=26)=>`<text ${idAttr(name)} x="${x}" y="${y}" font-size="${size}" fill="currentColor">${esc(value)}</text>`;
   const stage=content=>'<div class="fx-stage">'+content+'</div>';
   let component=event.component;
   if(component==='title')component='editorial-type';
   if(component==='edit-timeline')component='interface-reveal';
   let markup='',frontMarkup='';
   switch(component){
    case 'scene':{
     // Picture scene: each piece (emoji, text, image, window, card, check, arrow or B-roll video) lands on its own word.
     const W=C.logicalWidth||720,H=C.logicalHeight||1280;
     const look=C.look||{},rnd=n=>{const v=Math.sin((j0+n)*12.9898+(look.seed||7)*78.233)*43758.5453;return v-Math.floor(v)};let j0=0;
     // Marker look: hand-drawn paths wobble a little, deterministically.
     const wob=(pts,amp)=>look.stroke==='marker'?pts.map(([x,y],i)=>[x+(rnd(i*3+1)-.5)*amp,y+(rnd(i*3+2)-.5)*amp]):pts;
     const pathOf=pts=>'M'+pts.map(p=>p[0].toFixed(1)+' '+p[1].toFixed(1)).join('L');
     const sw=look.stroke==='marker'?6:4;
     markup=(inp.pieces||[]).map((pc,j)=>{
      j0=j*7;const k=pc.kind,w=(pc.w||.4)*W,h=(pc.h||.25)*H,size=(pc.size||(k==='emoji'?.2:.09))*W;let body='',style='';
      if(k==='emoji'){body=`<span class="fx-emoji" style="font-size:${size}px">${esc(pc.content)}</span>`+(pc.label?`<span class="fx-label">${esc(pc.label)}</span>`:'')}
      else if(k==='text'){body=esc(pc.content);style=`font-size:${size}px;`+(pc.w?`width:${pc.w*W}px;white-space:normal`:'white-space:nowrap')}
      else if(k==='image'){body=`<img src="${esc(pc.src)}" alt="">`;style=`width:${w}px;height:${h}px`}
      else if(k==='window'){body=`<div class="fx-bar"><i></i><i></i><i></i><span>${esc(pc.content)}</span></div><div class="fx-body">${pc.src?`<img src="${esc(pc.src)}" style="height:${h-70}px">`:esc(pc.body||'')}</div>`;style=`width:${w}px;height:${h}px`}
      else if(k==='card'){body=esc(pc.content);style=pc.w?`width:${w}px`:''}
      else if(k==='check'){body=`<svg viewBox="0 0 36 36" width="${size}" height="${size}"><path ${idAttr('draw'+j)} pathLength="1" stroke-width="${sw}" stroke-dasharray="1" stroke-dashoffset="1" d="${pathOf(wob([[5,18],[14,27],[31,7]],3))}"/></svg>`}
      else if(k==='circle'){const cw=w,ch=(pc.h||.08)*H,pts=Array.from({length:29},(_,i)=>{const a=-Math.PI*.6+i/28*Math.PI*2.15;return [cw/2+Math.cos(a)*(cw/2-8),ch/2+Math.sin(a)*(ch/2-8)]});
       body=`<svg viewBox="0 0 ${cw} ${ch}" width="${cw}" height="${ch}" style="overflow:visible"><path ${idAttr('draw'+j)} pathLength="1" stroke-width="${sw}" stroke-dasharray="1" stroke-dashoffset="1" d="${pathOf(wob(pts,6))}"/></svg>`}
      else if(k==='underline'){const uw=w,pts=Array.from({length:9},(_,i)=>[i/8*uw,10+(look.stroke==='marker'?Math.sin(i*1.7)*3:0)]);
       body=`<svg viewBox="0 0 ${uw} 20" width="${uw}" height="20" style="overflow:visible"><path ${idAttr('draw'+j)} pathLength="1" stroke-width="${sw}" stroke-dasharray="1" stroke-dashoffset="1" d="${pathOf(wob(pts,4))}"/></svg>`}
      else if(k==='arrow'){const to=pc.to||[pc.x+.2,pc.y],dx=(to[0]-pc.x)*W,dy=(to[1]-pc.y)*H,len=Math.hypot(dx,dy),a=Math.atan2(dy,dx)*180/Math.PI;
       body=`<svg viewBox="0 0 ${len+20} 40" width="${len+20}" height="40" style="transform:rotate(${a}deg);transform-origin:10px 20px"><path ${idAttr('draw'+j)} pathLength="1" stroke-width="${sw}" stroke-dasharray="1" stroke-dashoffset="1" d="${pathOf(wob([[10,20],[len*.5,look.stroke==='marker'?14:20],[len,20]],5))}M${len-16} 6L${len} 20L${len-16} 34"/></svg>`;style='transform-origin:10px 20px'}
      const font={hand:'var(--hand-font)',display:'var(--display-font)',body:'var(--body-font)',mono:'var(--mono-font)'}[pc.font];
      if(font)style+=`;font-family:${font}`;if(pc.color)style+=`;color:${pc.color==='accent'?'var(--fx-accent)':pc.color}`;
      if(pc.color&&(k==='check'||k==='circle'||k==='underline'||k==='arrow'))style+=`;--on-footage-accent:${pc.color==='accent'?'var(--fx-accent)':pc.color}`;
      if((pc.enter==='letters'||pc.enter==='words')&&(k==='text'||k==='card')){const parts=pc.enter==='letters'?[...String(pc.content)]:String(pc.content).split(/(\s+)/);body=parts.map(x=>/^\s+$/.test(x)?x:`<span class="fx-part" style="display:inline-block;white-space:pre">${esc(x)}</span>`).join('')}
      if(pc.rough)body=`<span style="display:inline-block;filter:url(#look-boil)">${body}</span>`;
      if(k==='tape'){body='';style+=`;width:${(pc.w||.16)*W}px;height:38px`}
      const html='<div '+idAttr('piece'+j)+' class="fx-piece'+(k==='text'?' fx-text':k==='window'?' fx-window':k==='card'?' fx-card':k==='tape'?' mat-tape':'')+(pc.material?' mat-'+pc.material:'')+'" style="opacity:0;'+style+'">'+body+'</div>';
      if(pc.layer==='behind')return html;frontMarkup+=html;return '';
     }).join('');break;}
    case 'depth':{
     // Depth moment: a softer, dimmer or dreamier room, or a paper/color backdrop, with the cutout in front.
     const bd=inp.backdrop||'blur';
     markup=bd==='paper'?'<div '+idAttr('back')+' class="fx-backdrop" style="background:#efe6d2"><svg width="720" height="1280" style="position:absolute;inset:0;mix-blend-mode:multiply"><rect width="720" height="1280" filter="url(#look-crumple)"/></svg></div>'
      :bd==='color'?'<div '+idAttr('back')+' class="fx-backdrop" style="background:'+esc(inp.color||'#111')+'"></div>'
      :bd==='dream'?'<div '+idAttr('back')+' class="fx-backdrop" style="background:radial-gradient(ellipse 60% 40% at 50% 30%,rgba(255,225,205,.22),rgba(255,225,205,0) 70%);mix-blend-mode:screen"></div>':'';break;}
    case 'notification-stack':
     markup=heading(inp.title||'One event at a time.')+figures('count')+'<p class="fx-small">Illustrative event count</p>'+Array.from({length:4},(_,j)=>div('row'+j,`<strong>${esc((inp.events||['File imported','Cut reviewed','Captions checked','Export ready'])[j]||'Next event')}</strong><span>A visible change, a clear result.</span>`,'fx-item fx-notify','style="top:300px"')).join('');break;
    case 'ranking-bars':
     markup=heading(inp.title||'A changing order.')+svg(line(135,50,135,440,'stroke="#b6c0ba"')+Array.from({length:3},(_,j)=>g('bar'+j,text('label'+j,(inp.labels||['Alpha','Beta','Gamma'])[j]||'Item',0,31)+`<rect ${idAttr('rect'+j)} x="135" y="7" width="0" height="35" fill="${j?'#bdc7c0':'var(--fx-accent)'}" rx="2"/>`+text('value'+j,'0',155,32,24))).join(''));break;
    case 'stat-chart':
     markup=heading(inp.title||'Follow the change.')+div('count','0','fx-number')+'<p class="fx-small">Illustrative values · one shared scale</p>'+svg(`<path d="M30 350H590M30 350V35" class="fx-rule" stroke="#b6c0ba"/><path ${idAttr('chart')} pathLength="1" fill="none" stroke="var(--fx-accent)" stroke-width="5" stroke-linecap="round"/><circle ${idAttr('dot')} r="7" fill="var(--fx-accent)"/>`+g('event',line(330,180,330,90)+text('event-label',inp.event||'A turning point',190,73,22)));break;
    case 'day-counter':
     markup=heading(inp.title||'Show the progress.')+'<p>Day</p>'+figures('count')+'<div class="fx-grid">'+Array.from({length:30},(_,j)=>`<div class="fx-day">${j+1}<svg viewBox="0 0 36 36"><path ${idAttr('day'+j)} d="M5 18L14 27L31 7" fill="none" stroke="var(--fx-accent)" stroke-width="3" pathLength="1" stroke-dasharray="1"/></svg></div>`).join('')+'</div>';break;
    case 'odometer':
     markup=heading(inp.title||'Make the number land.')+'<p class="fx-small">Only changing columns move.</p>'+div('digits',figures('count'),'fx-item','style="top:200px"')+div('unit',esc(inp.unit||'illustrative count'),'fx-item fx-small','style="top:390px"');break;
    case 'versus':
     markup=heading(inp.title||'Compare the same thing.')+svg(text('left',(inp.labels||['Option A','Option B'])[0],32,40,29)+text('right',(inp.labels||['Option A','Option B'])[1],365,40,29)+line(312,75,312,450,'stroke="#bbc3be"')+Array.from({length:3},(_,j)=>g('row'+j,text('criterion'+j,(inp.criteria||['Time','Steps','Cost'])[j],0,32,21)+`<rect ${idAttr('left'+j)} x="312" y="50" width="0" height="28" fill="var(--fx-accent)"/><rect ${idAttr('right'+j)} x="312" y="50" width="0" height="28" fill="#b7c1ba"/>`+text('lv'+j,'0',200,112,22)+text('rv'+j,'0',370,112,22))).join(''));break;
    case 'timeline':
     markup=heading(inp.title||'A sequence that connects.')+svg(`<path d="M45 180H580" stroke="#c4cdc6" stroke-width="3"/><path ${idAttr('line')} d="M45 180H580" stroke="var(--fx-accent)" stroke-width="4" pathLength="1" stroke-dasharray="1"/><circle ${idAttr('dot')} cy="180" r="9" fill="var(--fx-accent)"/>`+words.slice(0,3).map((w,j)=>g('step'+j,`<circle cx="${45+j*260}" cy="180" r="7" fill="var(--fx-accent)"/>`+line(45+j*260,180,45+j*260,260)+text('steptext'+j,w,Math.max(0,10+j*235),310,29))).join(''));break;
    case 'checklist':
     markup=heading(inp.title||'Build. Then check.')+words.slice(0,3).map((w,j)=>div('row'+j,check('check'+j)+esc(w),'fx-row',`style="top:${150+j*130}px"`)).join('');break;
    case 'editorial-type':
     markup=div('first',esc(inp.first||'Make it'),'fx-item','style="left:0;top:70px;font:700 105px/1 var(--display-font);letter-spacing:-.03em"')+div('second',esc(inp.second||'mean something.'),'fx-item','style="top:285px;width:610px;font:700 78px/1.04 var(--display-font);letter-spacing:-.03em"')+div('third',esc(inp.third||'Then let it hold.'),'fx-item','style="top:500px;font-size:30px"');break;
    case 'stack':
     markup=heading(inp.title||'One thought builds.')+words.slice(0,3).map((w,j)=>div('row'+j,esc(w),'fx-item',`style="left:0;top:${150+j*130}px;font:700 75px/1 var(--display-font);letter-spacing:-.03em"`)).join('');break;
    case 'icons':case 'chips':
     markup=heading(inp.title||(component==='icons'?'The action hits its target.':'A related group.'))+words.slice(0,3).map((w,j)=>div('tile'+j,esc(w),'fx-tile',`style="left:${j===1?300:20}px;top:${150+j*125}px"`)+`<svg class="fx-item" style="left:${j===1?300:20}px;top:${150+j*125}px" width="240" height="90"><path ${idAttr('strike'+j)} d="M5 62L210 25" stroke="var(--fx-accent)" stroke-width="5" pathLength="1" stroke-dasharray="1" fill="none"/></svg>`).join('');break;
    case 'stamp':
     markup=div('stamp',esc(inp.text||'Keep this.'),'fx-item','style="left:15px;top:240px;font:700 95px/1.05 var(--display-font);letter-spacing:-.03em"');break;
    case 'note':
     markup=heading(inp.title||'Point to the detail.')+svg(`<rect x="70" y="80" width="300" height="160" fill="none" stroke="#aab8af" stroke-width="2"/>`+text('detail','The useful detail',95,170,30)+`<path ${idAttr('arrow')} d="M560 370C450 390 400 320 330 260M330 260L340 296M330 260L365 268" fill="none" stroke="var(--fx-accent)" stroke-width="3" pathLength="1" stroke-dasharray="1"/>`+text('note',inp.text||'This is the part.',300,440,30));break;
    case 'swatches':
     markup=heading(inp.title||'Make it your own.')+['var(--ink)','var(--fx-accent)','#e1e5e1'].map((color,j)=>div('swatch'+j,`<div style="height:170px;background:${color}"></div><p style="font-size:20px">${esc((inp.labels||['Ink','Accent','Surface'])[j])}</p>`,'fx-item',`style="left:145px;top:210px;width:200px;height:235px;background:var(--paper);border:1px solid #b4c0b7;padding:10px"`)).join('');break;
    case 'meter':
     markup=heading(inp.title||'One state. Two views.')+figures('count')+svg(`<rect x="0" y="70" width="620" height="30" fill="#dce2dc"/><rect ${idAttr('fill')} x="0" y="70" width="0" height="30" fill="var(--fx-accent)"/>`)+div('unit','Illustrative progress','fx-item fx-small','style="top:400px"');break;
    case 'pile':
     markup=heading(inp.title||'Weight has a destination.')+div('pile',words.slice(0,3).map((w,j)=>div('tile'+j,esc(w),'fx-tile',`style="left:${45+j*80}px;top:${280-j*78}px;width:280px"`)).join(''),'fx-item','data-layout-allow-overflow="true" style="left:0;top:160px;width:624px;height:460px;overflow:hidden"');break;
    case 'prompt':case 'one-take':
     markup=heading(inp.title||(component==='prompt'?'Start with one instruction.':'Keep the same object.'))+div('seed',div('typed','','fx-item','style="left:25px;top:32px;font-size:27px;width:540px"')+div('result',esc(inp.result||'A clearer next step.'),'fx-item','style="left:25px;top:170px;width:540px;font:700 43px/1.1 var(--display-font)"')+div('anchor','','fx-item','style="right:22px;bottom:22px;width:15px;height:15px;border-radius:50%;background:var(--fx-accent)"'),'fx-item','style="left:0;top:220px;width:624px;height:320px;border:1px solid #aebbb2;background:var(--paper);overflow:hidden"')+div('pointer',pointer,'fx-pointer','style="left:570px;top:340px"');break;
    case 'comment':
     markup=heading(inp.title||'A question becomes an answer.')+div('question','<p class="fx-small">Illustrative question</p>'+div('typed','','','style="font-size:31px;line-height:1.2"'),'fx-item fx-paper','style="left:0;top:190px;width:590px;height:170px"')+div('reply','<p class="fx-small">Your reply</p><p>'+esc(inp.reply||'Start with your own footage.')+'</p>','fx-item fx-paper','style="left:42px;top:380px;width:560px"');break;
    case 'follow':
     markup=heading(inp.title||'Show the action.')+div('handle',esc(inp.handle||'Your creator name'),'fx-item','style="left:0;top:180px;font-size:34px"')+div('button',esc(inp.action||'Follow'),'fx-item','style="left:0;top:290px;width:330px;height:80px;border:1px solid currentColor;border-radius:8px;text-align:center;padding:20px;font-size:29px"')+div('pointer',pointer,'fx-pointer','style="left:290px;top:355px"');break;
    case 'swiss-grid':
     markup=svg(Array.from({length:7},(_,j)=>line(j*100+10,10,j*100+10,510,'stroke="#c7cec9"')).join('')+Array.from({length:6},(_,j)=>line(10,j*100+10,610,j*100+10,'stroke="#c7cec9"')).join('')+`<rect ${idAttr('field')} x="10" y="110" width="600" height="300" fill="var(--fx-accent)"/>`+`<circle ${idAttr('circle')} cx="60" cy="60" r="27" fill="currentColor"/>`+g('type',text('a',inp.first||'Shape the',35,235,64)+text('b',inp.second||'next thought.',35,315,64),'fill="white"'));break;
    case 'blueprint':{
     const diagram='<path d="M35 95H585V420H35ZM35 145H585M65 190H345V340H65ZM375 190H550M375 220H550M375 250H510M65 380H150M170 380H280M300 380H420M440 380H550" fill="none" stroke="currentColor" stroke-width="2" pathLength="1"/>';
     markup=heading(inp.title||'The same drawing, resolved.')+svg(g('draft',diagram)+g('blue',`<rect x="0" y="65" width="624" height="400" fill="var(--fx-accent)"/><g color="white">${diagram}</g>`)+g('dimensions',line(35,470,585,470)+line(35,455,35,490)+line(585,455,585,490)+text('dim','550 units · illustrative',180,510,22)));break;}
    case 'interface-reveal':case 'screen-zoom':
     markup=heading(inp.title||(component==='screen-zoom'?'Focus inside the window.':'The preview becomes the edit.'))+div('shell','<p style="margin:0;font-size:21px">Your workspace</p>'+div('tracks','<div style="height:24px;background:#aabbb0;width:95%"></div><div style="height:24px;background:#c8cfc8;width:75%;margin-top:10px"></div><div style="height:24px;background:#b7c2c8;width:84%;margin-top:10px"></div>','fx-item','style="left:22px;top:410px;width:550px"')+div('playhead','','fx-item','style="left:125px;top:410px;width:2px;height:95px;background:var(--ink)"'),'fx-item','style="left:0;top:125px;width:624px;height:550px;border:1px solid #aab8ae;border-radius:10px;padding:22px;background:transparent"')+div('pointer',pointer,'fx-pointer','style="left:290px;top:585px"');break;
    case 'before-after-slider':
     markup='';break;
    case 'media-grid':markup='';break;
    case 'frame-break':markup=heading(inp.title||'Beyond the frame.');break;
    case 'subject-copies':markup=heading(inp.title||'One performance. More presence.');break;
    case 'subject-light':markup=heading(inp.text||'Bring the idea forward.');break;
    case 'subject-plate':markup=heading(inp.title||'A different setting. The same person.');break;
    case 'cutout-interface':
     markup=heading(inp.title||'Put the process behind you.')+svg(`<rect x="0" y="55" width="620" height="420" fill="#e7ece7" rx="8"/><path d="M0 115H620M155 115V475" stroke="#b8c4b9" fill="none"/>`+text('app-label','Illustrative workspace',22,92,23)+text('sidebar','Your edit',20,163,21)+Array.from({length:4},(_,j)=>`<rect x="180" y="${150+j*70}" width="${350-j*35}" height="35" fill="${j%2?'#c3cdc4':'#aebfb2'}" rx="3"/>`).join(''));break;
    case 'rear-type':
     markup='';break;
    case 'face-reframe':markup='';break;
    case 'crt':markup='';break;
    default:throw Error('Missing effect renderer: '+component);
   }
   host.innerHTML=stage(markup)+(inp.illustrative?'<span class="fx-illustrative">Illustrative effect construction · silent sample</span>':'');
   let host2=null;
   if(component==='scene'||component==='depth'){host.innerHTML=markup;
    const fp=document.getElementById('front-plane');
    if(frontMarkup&&fp&&C.hasForeground){host2=document.createElement('div');host2.className=host.className;host2.style.opacity='0';fp.appendChild(host2);host2.innerHTML=frontMarkup}
    else if(frontMarkup)host.innerHTML+=frontMarkup}
   if(component==='before-after-slider')host.innerHTML='<div class="fx-item" '+idAttr('divider')+' style="left:360px;top:0;width:2px;height:1280px;background:white"><span style="position:absolute;left:-20px;top:820px;width:42px;height:42px;border-radius:50%;background:white;color:#202124;text-align:center;font-size:26px">↔</span></div>';
   if(component==='rear-type')host.innerHTML='<div '+idAttr('rear')+' style="position:absolute;inset:0;clip-path:url(#subject-hole)"><div '+idAttr('word')+' style="position:absolute;left:48px;top:140px;width:624px;font:700 110px/1.01 var(--display-font);letter-spacing:-.03em">'+esc(inp.text||'Room for the idea.')+'</div></div>';
   if(component==='crt')host.innerHTML='<div '+idAttr('screen-line')+' style="position:absolute;left:0;top:640px;width:720px;height:2px;background:#e6ece7"></div>';
   if(component==='stack'&&inp.exit==='flip'){
    const group=document.createElement('div');group.id=prefix('stack-group');Object.assign(group.style,{position:'absolute',left:'0',top:'0',width:'624px',height:'620px',transformOrigin:'50% 50%',backfaceVisibility:'visible'});
    host.querySelector('.fx-stage').appendChild(group);[0,1,2].forEach(j=>group.appendChild(n('row'+j)));
   }
   const depth=['media-orbit','frame-break','subject-copies','media-grid','cutout-interface','subject-light','subject-plate'].includes(component);
   if(depth){
    // The layout inspector treats a VP9-alpha video as an opaque rectangle.
    // These headings intentionally sit behind the source-matched subject.
    host.querySelectorAll('h2').forEach(v=>v.setAttribute('data-layout-allow-occlusion','true'));
    const note=host.querySelector('.fx-illustrative');if(note)note.remove();
   }
   if(component==='subject-light')host.querySelectorAll('h2').forEach(v=>{v.style.color='white';v.style.textShadow='0 1px 2px #0006'});
   const box=event.box||inp.box;
   if(box){const stage=host.querySelector('.fx-stage');if(stage){stage.style.left=Number(box[0])+'px';stage.style.top=Number(box[1])+'px';stage.style.transform=`scale(${Number(box[2])/624})`;stage.style.transformOrigin='0 0'}}
   const alpha=(name,a)=>{if(n(name))n(name).style.opacity=String(clamp(a))};
   const transform=(name,x=0,y=0,s=1,r=0)=>{if(n(name))n(name).style.transform=`translate(${x}px,${y}px) scale(${s}) rotate(${r}deg)`};
   const draw=(name,p)=>{if(n(name))n(name).style.strokeDashoffset=String(1-clamp(p))};
   function digits(value){
    value=Math.max(0,Math.min(10**digitsCount-1,value));const floor=Math.floor(value),fraction=value-floor;
    for(let j=0;j<digitsCount;j++){
     const unit=10**(digitsCount-1-j),a=Math.floor(floor/unit)%10,b=(a+1)%10;
     const advancing=floor%unit===unit-1?fraction:0;
     const first=n('count-'+j+'a'),second=n('count-'+j+'b');
     if(!first)continue;
     first.textContent=String(a);second.textContent=String(b);
     first.style.transform=`translateY(${-advancing*100}%)`;
     second.style.transform=`translateY(${100-advancing*100}%)`;
    }
   }
   function render(time,api){
    const active=time>=event.start&&time<event.end;host.style.opacity=active?'1':'0';if(host2)host2.style.opacity=active?'1':'0';if(!active)return;
    const q=MotionCraft.clock(event,time,C),full=['before-after-slider','rear-type','face-reframe','crt','interface-reveal','screen-zoom','frame-break','subject-copies','media-grid','cutout-interface','subject-light','subject-plate'].includes(component);
    if(C.layout==='effects'&&C.demo){
     api.video('base',430,820,.34,1,0,10);api.alpha('caption',0);
     if(full)api.video('base');
    }
    const s=(at,length=.7)=>E((q-at)/length),pop=(at)=>P.motion(q,at,'icon',.45);
    const arrive=(name,at,kind='card')=>{const a=P.motion(q,at,kind,.4);alpha(name,a.alpha);transform(name,0,a.y,a.scale)};
    switch(component){
     case 'scene':{
      // Real seconds: each piece enters on its own word with a measured curve, moves on its words,
      // hands off into another piece or leaves on `off`; everything clears in the last 0.2s.
      const W=C.logicalWidth||720,H=C.logicalHeight||1280,S=C.pixelScale||1,ease4=x=>1-Math.pow(1-clamp(x),4);
      const pieces=inp.pieces||[],byId={};pieces.forEach((pc,j)=>{if(pc.id)byId[pc.id]=pc});
      const place=pc=>{let x=pc.x,y=pc.y,sc=1;for(const m of pc.moves||[]){const p=E((time-m.on)/(m.seconds||.4));if(p<=0)break;x=L(x,m.x??x,p);y=L(y,m.y??y,p);sc=L(sc,m.scale??sc,p)}return {x,y,sc}};
      const fadeAll=1-clamp((time-(event.end-.2))/.2);
      pieces.forEach((pc,j)=>{
       const age=time-pc.on,node=n('piece'+j);let alphaV=age>=0?1:0,dx=0,dy=0,sc=1,rot=pc.rotate??(((C.look&&C.look.tilt)||0)*(2*(((Math.sin((j*7+5)*12.9898+((C.look&&C.look.seed)||7)*78.233)*43758.5453)%1+1)%1)-1));
       const enter=pc.enter||(pc.kind==='check'||pc.kind==='arrow'?'draw':'pop');
       if(age>=0){
        if(['pop','drop','rise','stamp'].includes(enter)){const m=P.motion(age,0,{pop:'icon',drop:'card',rise:'calm',stamp:'stamp'}[enter],1);alphaV=m.alpha;dy=m.y;sc=m.scale}
        else if(enter==='slide-left'||enter==='slide-right'){dx=(enter==='slide-left'?1:-1)*260*(1-ease4(age/.3));alphaV=clamp(age/.12)}
        else if(enter==='fade')alphaV=clamp(age/.2);
        else if(enter==='write'&&node){node.style.clipPath=`inset(-30% ${(1-ease4(age/.5))*100}% -30% -10%)`}
        else if(enter==='blurin'&&node){alphaV=E(age/.55);node.style.filter=`blur(${(1-ease4(age/.55))*14}px)`;sc=1.03-.03*ease4(age/.55)}
        else if(enter==='glass'&&node){const x=clamp(age/.6);sc=.25+.75*(1-Math.exp(-6.5*x)*Math.cos(9*x));alphaV=clamp(age/.12);node.style.filter=`blur(${(1-ease4(x))*8}px)`}
        else if(enter==='slap'){const q=Math.floor(age*12)/12,x=clamp(q/.28),c=1.6,back=1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2);sc=1.22-.22*back;rot+=(1-ease4(x))*7;alphaV=clamp(q/.04+.01)}
        else if((enter==='letters'||enter==='words')&&node){const parts=[...node.querySelectorAll('.fx-part')],gap=(pc.seconds||.5)/Math.max(1,parts.length);parts.forEach((sp,i)=>{const x=clamp((age-i*gap)/.35);sp.style.opacity=String(E(x));sp.style.transform=`translateY(${(1-ease4(x))*18}px)`;sp.style.filter=`blur(${(1-ease4(x))*6}px)`})}
        else if(enter==='track'&&node){const x=clamp(age/.9);alphaV=E(x);node.style.letterSpacing=`${(pc.spacing||.1)+.6*(1-ease4(x))}em`;node.style.filter=`blur(${(1-ease4(x))*12}px)`}
        if(enter==='draw'||['check','arrow','circle','underline'].includes(pc.kind)){const d=n('draw'+j);if(d)d.style.strokeDashoffset=String(1-ease4(age/.35))}
        if(enter==='type'&&node){const target=pc.kind==='window'?node.querySelector('.fx-body'):node,text=String(pc.kind==='window'?(pc.body||''):(pc.content||''));if(target)target.textContent=text.slice(0,Math.floor(age*22))}
       }
       let at=place(pc);
       if(pc.into&&byId[pc.into]){const go=pc.off??event.end-.45,p=E((time-go)/.4),t=place(byId[pc.into]);at={x:L(at.x,t.x,p),y:L(at.y,t.y,p),sc:L(at.sc,.25,p)};alphaV*=1-clamp((p-.6)/.4)}
       else if(pc.off!==undefined)alphaV*=1-clamp((time-pc.off)/.18);
       alphaV*=fadeAll;const cx=at.x*W+dx,cy=at.y*H+dy,s2=sc*at.sc;
       if(pc.kind==='video'){
        const v=document.getElementById(pc.media),bw=(pc.w||.5)*W,bh=(pc.h||.3)*H;if(!v)return;
        Object.assign(v.style,{left:((cx-bw/2)*S)+'px',top:((cy-bh/2)*S)+'px',width:(bw*S)+'px',height:(bh*S)+'px',objectFit:'cover',borderRadius:(16*S)+'px',transformOrigin:'50% 50%',transform:`scale(${s2})`,opacity:String(clamp(alphaV)),zIndex:'60',clipPath:'none'});
        alpha('piece'+j,0);return;
       }
       if(!node)return;node.style.opacity=String(clamp(alphaV));if(pc.layer==='behind'&&alphaV>.01&&api.subject)api.subject({alpha:1});
       node.style.transform=pc.kind==='arrow'?`translate(${cx-10}px,${cy-20}px) scale(${s2})`:`translate(${cx}px,${cy}px) translate(-50%,-50%) scale(${s2}) rotate(${rot}deg)`;
      });break;}
     case 'depth':{
      const ease4=x=>1-Math.pow(1-clamp(x),4),inP=ease4((time-event.start)/.45),outP=ease4((event.end-time)/.35),e=Math.min(inP,outP),amt=inp.amount??.7,bd=inp.backdrop||'blur';
      if(bd==='blur'&&api.plate)api.plate({blur:10*amt*e,bright:1-.35*amt*e});
      if(bd==='dim'&&api.plate)api.plate({bright:1-.5*amt*e});
      if(bd==='dream'&&api.plate){api.plate({blur:3*amt*e,bright:1+.05*e,sat:1+.05*e});alpha('back',e)}
      if(bd==='paper'||bd==='color'){const b=n('back');if(b){alpha('back',1);const w=inP*(720+120),o=(1-outP)*(720+120);b.style.clipPath=`polygon(${o}px 0,${w}px 0,${w-30}px 320px,${w}px 640px,${w-24}px 960px,${w}px 1280px,${o}px 1280px)`}}
      if((inp.subject||'sharp')!=='none'&&api.subject){
       let sticker=null;
       if(inp.subject==='sticker'){const q=Math.floor((time-event.start)*12)/12,x=clamp(q/.3),c=1.6,back=1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2);sticker={rot:(inp.tilt??-3)+(1-ease4(x))*6,scale:(inp.scale??.93)+.15*(1-back)}}
       api.subject({alpha:bd==='paper'||bd==='color'?1:Math.min(1,e*4),sticker})}
      break;}
     case 'notification-stack':{
      const arrivals=[.2,1.9,3.25,4.1],count=arrivals.filter(t=>q>=t).length;digits(count);
      arrivals.forEach((at,j)=>{const a=pop(at),depth=Math.max(0,count-j-1);alpha('row'+j,a.alpha);transform('row'+j,0,depth*97+a.y,1-depth*.025);n('row'+j).style.zIndex=String(10+j)});break;}
     case 'ranking-bars':{
      const start=inp.from||[24,68,42],end=inp.values||[88,63,54],p=s(1.5,4),max=inp.max||100;
      const ranks=arr=>arr.map((v,j)=>[v,j]).sort((a,b)=>b[0]-a[0]).reduce((out,v,j)=>(out[v[1]]=j,out),[]),a=ranks(start),b=ranks(end);
      start.forEach((v,j)=>{const current=L(v,end[j],p),width=380*current/max;transform('bar'+j,0,65+L(a[j],b[j],p)*115);n('rect'+j).setAttribute('width',width);n('value'+j).setAttribute('x',150+width);n('value'+j).textContent=Math.round(current)});break;}
     case 'stat-chart':{
      const values=inp.values||[12,15,19,28,65,84],max=inp.max||100,points=values.map((v,j)=>[30+j*560/(values.length-1),350-v/max*300]),p=s(.2,6),index=p*(values.length-1),j=Math.min(values.length-2,Math.floor(index)),f=index-j;
      const tip=[L(points[j][0],points[j+1][0],f),L(points[j][1],points[j+1][1],f)],visible=points.slice(0,j+1).concat([tip]);
      n('chart').setAttribute('d','M'+visible.map(v=>v.join(' ')).join('L'));n('chart').style.strokeDasharray='none';n('chart').style.strokeDashoffset='0';
      n('dot').setAttribute('cx',tip[0]);n('dot').setAttribute('cy',tip[1]);n('count').textContent=String(Math.round(L(values[j],values[j+1],f)));
      const eventIndex=Math.min(values.length-1,inp.event_index??3),anchor=points[eventIndex],top=Math.max(35,anchor[1]-85);n('event').querySelector('path').setAttribute('d',`M${anchor[0]} ${anchor[1]}L${anchor[0]} ${top}`);n('event-label').setAttribute('x',Math.max(20,anchor[0]-180));n('event-label').setAttribute('y',top-15);alpha('event',E((index-eventIndex)/.25));break;}
     case 'day-counter':{
      const day=L(1,30,s(.4,6.7));digits(day);Array.from({length:30},(_,j)=>draw('day'+j,clamp((day-j-1)*2)));break;}
     case 'odometer':{
      const values=inp.values||[12,37,120],p=s(1,5.5)*(values.length-1),j=Math.min(values.length-2,Math.floor(p));digits(L(values[j],values[j+1],p-j));break;}
     case 'versus':
      [0,1,2].forEach(j=>{const p=s(.7+j*1.4,1),a=(inp.left||[45,68,80])[j],b=(inp.right||[75,55,92])[j],max=inp.max||100,aw=270*a/max*p,bw=270*b/max*p;transform('row'+j,0,80+j*125);alpha('row'+j,q>.7+j*1.4?1:0);n('left'+j).setAttribute('x',312-aw);n('left'+j).setAttribute('width',aw);n('right'+j).setAttribute('width',bw);n('lv'+j).textContent=Math.round(a*p);n('rv'+j).textContent=Math.round(b*p)});break;
     case 'timeline':{
      const p=s(.25,5.8);draw('line',p);n('dot').setAttribute('cx',45+535*p);[0,1,2].forEach(j=>{const a=P.motion(q,.25+j*2.8,'icon',.5);alpha('step'+j,a.alpha);transform('step'+j,0,a.y,1)});break;}
     case 'checklist':
      // Each row arrives with its own check, so a row can land on the word that names it (--steps).
      [0,1,2].forEach(j=>{arrive('row'+j,1.5+j*1.5,'calm');draw('check'+j,s(1.8+j*1.5,.35))});break;
     case 'editorial-type':{
      const a=P.motion(q,.05,'title',.25),promote=s(2.5,.6);alpha('first',a.alpha);transform('first',0,-60*promote+a.y,L(a.scale,.45,promote));n('first').style.transformOrigin='0 0';n('second').style.clipPath=`inset(0 ${(1-s(3.1,.75))*100}% 0 0)`;arrive('third',6,'stamp');break;}
     case 'stack':
      if(inp.exit==='flip'){
       const collect=s(6,.55),turn=s(7,.8),release=s(7.8,.5);
       [0,1,2].forEach(j=>{arrive('row'+j,.2+j*.65,j===1?'title':'card');const y=(1-collect)*0+collect*(-j*115);n('row'+j).style.transform+=` translateY(${y*(1-release)}px) scaleY(${1-.85*collect*(1-release)}) rotateY(${turn>.5?180:0}deg)`});
       n('stack-group').style.transform=`perspective(1000px) rotateY(${turn*180}deg)`;
      }else [0,1,2].forEach(j=>{arrive('row'+j,.2+j*.65,j===1?'title':'card');const collapse=s(7.5+j*.08,.4);n('row'+j).style.transform+=` scaleY(${1-collapse}) translateX(${collapse*400}px)`});break;
     case 'icons':case 'chips':
      [0,1,2].forEach(j=>{const a=P.motion(q,.3+j*.45,'icon',.6),strike=component==='icons'?s(4+j*.6,.3):0,leave=s(7.3,.7);alpha('tile'+j,a.alpha*(1-leave));transform('tile'+j,(j%2?1:-1)*35*(1-a.scale)+leave*250,a.y+strike*8,1-.04*strike,(j-1)*2*(1-leave));draw('strike'+j,strike*(1-leave));n('strike'+j).parentElement.style.opacity=String(1-leave)});break;
     case 'stamp':{
      const a=P.motion(q,1,'stamp',.7);alpha('stamp',a.alpha);transform('stamp',0,a.y,a.scale,-4*(1-s(1.1,.5)));break;}
     case 'note':draw('arrow',s(2,1));alpha('note',s(1,.3));break;
     case 'swatches':
      [0,1,2].forEach(j=>{const a=pop(.3+j*.2),fan=s(1.6,1.3);alpha('swatch'+j,a.alpha);transform('swatch'+j,(j-1)*170*fan,a.y,1,(j-1)*10*fan)});break;
     case 'meter':{
      const values=inp.values||[0,35,68,100],pos=s(.4,6)*(values.length-1),j=Math.min(values.length-2,Math.floor(pos)),value=L(values[j],values[j+1],pos-j);digits(value);n('fill').setAttribute('width',620*value/100);break;}
     case 'pile':
      [0,1,2].forEach(j=>{const at=.25+j*.7,fall=P.fall(Math.max(0,q-at),{distance:450,gravity:1500,restitution:.14}),leave=s(7.6,.6);alpha('tile'+j,q>=at?1:0);transform('tile'+j,leave*800,fall,1,(j-1)*2*(1-leave))});break;
     case 'prompt':case 'one-take':{
      const grow=s(.3,.65),open=component==='one-take'?s(4.7,.65):s(5.7,.7);
      n('seed').style.clipPath=`inset(${L(135,0,grow)}px ${L(287,0,grow)}px round ${L(30,12,grow)}px)`;
      n('seed').style.height=L(100,320,open)+'px';
      n('typed').textContent=(inp.text||'Make the next step clearer.').slice(0,Math.floor(Math.max(0,q-1.2)*13));
      alpha('result',open);alpha('pointer',s(3,.2)*(1-s(6.1,.3)));transform('pointer',-30*s(3,.8),-30*s(3,.8),1-.15*(s(4.05,.1)-s(4.22,.1)));n('anchor').style.transform=`scale(${1+.3*(s(4.2,.15)-s(4.5,.2))})`;break;}
     case 'comment':
      n('typed').textContent=(inp.text||'Where should I start?').slice(0,Math.floor(Math.max(0,q-.6)*13));transform('question',0,-45*s(3.4,.5));arrive('reply',4.1,'icon');break;
     case 'follow':{
      const press=s(3.1,.12)-s(3.35,.2);transform('button',0,0,1-.05*press);n('button').textContent=q>3.5?(inp.result||'Following ✓'):(inp.action||'Follow');transform('pointer',-110*s(1.8,.9),-10*s(1.8,.9),1-.15*press);alpha('pointer',1-s(5,.35));break;}
     case 'swiss-grid':{
      const p=s(.4,2.2),x=q<1.6?L(0,300,s(.4,1)):300,y=200*s(1.6,.8);transform('circle',x,y,1);transform('field',0,0,s(2.5,.6));n('field').style.transformOrigin='360px 260px';alpha('type',q>3.1?1:0);n('type').setAttribute('color','white');n('a').setAttribute('fill','white');n('b').setAttribute('fill','white');break;}
     case 'blueprint':{
      const p=s(.1,2.7),reveal=s(3.5,1.5);n('draft').querySelector('path').style.strokeDasharray='1';n('draft').querySelector('path').style.strokeDashoffset=String(1-p);n('blue').style.clipPath=`inset(0 ${(1-reveal)*100}% 0 0)`;alpha('dimensions',s(5.2,.5));break;}
     case 'interface-reveal':case 'screen-zoom':{
      const p=s(.3,1),shell=s(1,.5),zoom=component==='screen-zoom'?1+.5*s(4,1.5):1;
      alpha('shell',shell);alpha('tracks',s(2,.3));transform('playhead',310*s(3,3));
      api.windowVideo('base',L(0,70,p),L(0,400,p),L(720,580,p),L(1280,280,p),280*p,1,zoom);
      alpha('pointer',s(2.5,.2));transform('pointer',100*s(2.8,.7),-75*s(2.8,.7));break;}
     case 'before-after-slider':{
      const split=.15+.7*s(.6,3.6)-.35*s(5.8,1.5);api.video('compare',0,0,1,1);document.getElementById('compare').style.clipPath=`inset(0 ${(1-split)*100}% 0 0)`;transform('divider',(split-.5)*720);break;}
     case 'rear-type':{
      const a=P.motion(q,.1,'title',.3);alpha('word',a.alpha);transform('word',0,a.y,a.scale);if(C.hasForeground){api.video('subject');n('rear').style.clipPath='none'}break;}
     case 'face-reframe':{
      // Real-time natural camera (MotionCraft.camera): no automatic zoom-back mid-thought.
      const cam=MotionCraft.camera(event,time,C);api.video('base',cam.x,cam.y,cam.scale);break;}
     case 'crt':{
      const aperture=s(.1,.45)*(1-s(8.8,.4)),top=(1-aperture)*49.9;
      const base=document.getElementById('base');base.style.clipPath=`inset(${top}% 0 ${top}% 0)`;base.style.filter='grayscale(1) contrast(1.06)';alpha('screen-line',1-aperture);break;}
     case 'frame-break':{
      const p=s(.7,1.1),scale=1-.2*p;api.video('base',72*p,80*p,scale);api.video('subject',72*p,80*p,scale);
      document.getElementById('base').style.clipPath=`inset(${420*p*C.pixelScale}px 0 ${160*p*C.pixelScale}px 0 round ${12*C.pixelScale}px)`;
      document.getElementById('subject').style.clipPath=`inset(0 0 ${160*p*C.pixelScale}px 0)`;break;}
     case 'subject-copies':{
      const left=P.motion(q,1.2,'icon',.35),right=P.motion(q,2.3,'icon',.35),out=1-s(7.5,.6);
      api.video('subject-a',-65,500+left.y,.62*left.scale,left.alpha*out);api.video('subject-b',340,500+right.y,.62*right.scale,right.alpha*out);break;}
     case 'subject-light':{
      const p=s(.6,.65)*(1-s(7.5,.55));api.video('subject');document.getElementById('base').style.filter=`brightness(${1-.48*p}) saturate(${1-.18*p})`;break;}
     case 'subject-plate':{
      const p=s(.7,.8)*(1-s(8,.7));api.video('base',0,0,1,1-p);api.video('subject');break;}
     case 'cutout-interface':{
      const p=s(.7,1);api.video('base',0,0,1,1-p);api.video('subject',80*p,500*p,1-.2*p);break;}
     case 'media-grid':{
      api.video('subject');['a','b','c'].forEach((name,j)=>{const a=P.motion(q,.4+j*.18,'card',.4);api.video('media-'+name,25+j*230,100+a.y,.28,a.alpha,0,8);document.getElementById('media-'+name).style.zIndex='40'});break;}
    }
   }
   return {event,host,render};
  });
  return {render:(time,api)=>instances.forEach(v=>v.render(time,api)),instances};
 }
 root.MotionEffects=Object.freeze({install,supported,version:'2.1.0'});
})(globalThis);
