/* Original optional material effects. Three.js is MIT; see assets/three/LICENSE. */
import * as THREE from '../../assets/three/three.module.js';
const P=globalThis.MotionParts,E=P.ease;
function mesh(g,m,parent,x=0,y=0,z=0){const o=new THREE.Mesh(g,m);o.position.set(x,y,z);parent.add(o);return o}
function create(event,C,parent){
 const component=event.component,inp=event.inputs||{};
 if(!['interface-burn'].includes(component))throw Error('Unsupported material component.');
 const box=inp.viewport||[0,650,720,550];
 const canvas=document.createElement('canvas');Object.assign(canvas.style,{position:'absolute',left:box[0]+'px',top:box[1]+'px',width:box[2]+'px',height:box[3]+'px'});parent.appendChild(canvas);
 const renderer=new THREE.WebGLRenderer({canvas,alpha:true,antialias:true,preserveDrawingBuffer:true});renderer.setPixelRatio(1);renderer.setSize(Math.round(box[2]*C.pixelScale),Math.round(box[3]*C.pixelScale),false);renderer.outputColorSpace=THREE.SRGBColorSpace;
 const scene=new THREE.Scene(),camera=new THREE.PerspectiveCamera(35,box[2]/box[3],.1,100),group=new THREE.Group();scene.add(group);const video=document.getElementById('base');let animate=()=>{};
 if(component==='interface-burn'){

  
  const board=document.createElement('canvas');board.width=1248;board.height=760;const b=board.getContext('2d'),tex=new THREE.CanvasTexture(board);tex.colorSpace=THREE.SRGBColorSpace;const pieces=[];
  const vertex='varying vec2 vUv;void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}';
  const fragment=`uniform sampler2D image;uniform vec2 offset;uniform vec2 repeat;uniform float heat;uniform float burn;uniform float life;varying vec2 vUv;
   float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1.,0.)),f.x),mix(hash(i+vec2(0.,1.)),hash(i+vec2(1.)),f.x),f.y);}
   void main(){vec2 uv=offset+vUv*repeat;float n=noise(uv*24.)*.5+noise(uv*63.)*.22;float front=uv.y+(n-.35)*.12;float alive=smoothstep(burn-.016,burn+.012,front);if(alive*life<.01)discard;vec4 c=texture2D(image,uv+vec2(sin(uv.y*35.)*.0018*heat,0.));float edge=1.-smoothstep(.005,.04,abs(front-burn));float charred=1.-smoothstep(.02,.085,front-burn);c.rgb=mix(c.rgb,vec3(.055,.027,.015),charred*.86);c.rgb=mix(c.rgb,vec3(1.,.27,.028),edge*.94);c.rgb+=vec3(.12,.018,0.)*heat*(1.-uv.y)*.3;gl_FragColor=vec4(c.rgb,alive*life);}`;
  for(let row=0;row<4;row++)for(let col=0;col<8;col++){
   const m=new THREE.ShaderMaterial({uniforms:{image:{value:tex},offset:{value:new THREE.Vector2(col/8,row/4)},repeat:{value:new THREE.Vector2(1/8,1/4)},heat:{value:0},burn:{value:-.2},life:{value:1}},vertexShader:vertex,fragmentShader:fragment,transparent:true,side:THREE.DoubleSide,depthWrite:false});
   const p=mesh(new THREE.PlaneGeometry(.7,.8),m,group,-2.45+col*.7,-1.2+row*.8,0);pieces.push({p,row,col,x:p.position.x,y:p.position.y});
  }
  const pos=new Float32Array(64*3),alpha=new Float32Array(64),geometry=new THREE.BufferGeometry();geometry.setAttribute('position',new THREE.BufferAttribute(pos,3));geometry.setAttribute('a',new THREE.BufferAttribute(alpha,1));
  const ember=new THREE.Points(geometry,new THREE.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{pixelScale:{value:C.pixelScale}},vertexShader:'attribute float a;varying float vA;uniform float pixelScale;void main(){vA=a;vec4 p=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*p;gl_PointSize=clamp(14./-p.z,1.,4.)*pixelScale;}',fragmentShader:'varying float vA;void main(){float r=length(gl_PointCoord-.5);if(r>.5||vA<.01)discard;gl_FragColor=vec4(mix(vec3(.21,.13,.08),vec3(1.,.42,.08),vA),vA*(1.-smoothstep(.25,.5,r)));}'}));group.add(ember);
  function paint(q){
   b.fillStyle='#f6f7f3';b.fillRect(0,0,1248,760);b.fillStyle='#202b25';b.font='700 55px sans-serif';b.fillText('Your edit',55,85);b.font='24px sans-serif';b.fillText('Illustrative timeline',55,132);
   const current=document.getElementById('__render_frame_base__')||video;
   if(current?.naturalWidth||current?.readyState>=2){b.save();b.beginPath();b.rect(760,45,420,340);b.clip();b.drawImage(current,760,45,420,747);b.restore()}
   const colors=['#9db4a4','#bdc7bd','#aebbc5'];for(let j=0;j<3;j++){b.fillStyle=colors[j];const n=Math.floor(q>1+j*.5?5:0);for(let i=0;i<n;i++)b.fillRect(55+i*220,430+j*85,195,57)}
   b.fillStyle='#263c2d';const x=100+980*E((q-1.7)/2.2);b.fillRect(x,420,3,270);tex.needsUpdate=true;
  }
  const rand=n=>{const x=Math.sin(n*12.9898)*43758.5453;return x-Math.floor(x)};
  animate=q=>{paint(q);group.rotation.y=.08*(1-E(q/2));group.rotation.x=-.025;camera.position.set(0,.2,8.2);camera.lookAt(0,0,0);const heat=E((q-2.9)/.8),burn=-.15+1.4*E((q-4)/3.4);
   pieces.forEach(({p,row,col,x,y},j)=>{const age=Math.max(0,q-(4.5+row*.38+rand(j+3)*.25));p.position.set(x+(rand(j+1)-.5)*age*1.3,y+age*(.5+rand(j+2))-.7*age*age,age*(rand(j+8)-.3));p.rotation.set(age*(rand(j+5)-.5)*2,age*(rand(j+10)-.5)*2,age*(rand(j+14)-.5));p.material.uniforms.heat.value=heat;p.material.uniforms.burn.value=burn;p.material.uniforms.life.value=1-E(age/1.5)});
   for(let i=0;i<64;i++){const row=i%4,col=Math.floor(i/8)%8,age=q-(4.2+row*.42+rand(i+77)*.7);alpha[i]=age>0&&age<1.8?Math.pow(1-age/1.8,1.5):0;pos[i*3]=-2.45+col*.7+(rand(i+19)-.5)*Math.max(0,age);pos[i*3+1]=-1.2+row*.8+Math.max(0,age)*(1.5+rand(i+28));pos[i*3+2]=Math.max(0,age)*(rand(i+39)-.5)}geometry.attributes.position.needsUpdate=true;geometry.attributes.a.needsUpdate=true;
  };

 }
 function render(time){const active=time>=event.start&&time<event.end;canvas.style.opacity=active?'1':'0';if(!active)return;animate(MotionCraft.clock(event,time,C));renderer.render(scene,camera)}
 return {render,canvas,scene,renderer,camera};
}
globalThis.MotionThree=Object.freeze({create,THREE,version:'3.0.0'});
