/* Original deterministic optical sampler. MIT, as the kit. No network or clock. */
(function(global){
  'use strict';
  const VERTEX=`attribute vec2 a_position;void main(){gl_Position=vec4(a_position,0.,1.);}`;
  const FRAGMENT=`precision highp float;
  uniform sampler2D u_scene;
  uniform vec2 u_resolution;
  uniform vec2 u_light;
  uniform int u_count;
  uniform vec4 u_rect[4];
  uniform vec4 u_material[4];
  uniform vec4 u_tint[4];
  float roundedBox(vec2 p,vec2 b,float r){vec2 q=abs(p)-(b-vec2(r));return length(max(q,0.))+min(max(q.x,q.y),0.)-r;}
  vec3 source(vec2 p){return texture2D(u_scene,vec2(clamp(p.x/u_resolution.x,0.001,0.999),clamp(1.-p.y/u_resolution.y,0.001,0.999))).rgb;}
  void main(){
    vec2 p=vec2(gl_FragCoord.x,u_resolution.y-gl_FragCoord.y);
    vec4 rect=vec4(0.);vec4 mat=vec4(0.);vec4 tint=vec4(0.);float dist=100000.;
    for(int i=0;i<4;i++){
      if(i>=u_count)break;
      vec4 r=u_rect[i];float d=roundedBox(p-r.xy,r.zw*.5,u_material[i].x);
      if(d<dist){dist=d;rect=r;mat=u_material[i];tint=u_tint[i];}
    }
    if(u_count==0||dist>24.){gl_FragColor=vec4(0.);return;}
    vec2 q=p-rect.xy;vec2 halfSize=rect.zw*.5;
    float dx=roundedBox(q+vec2(.5,0.),halfSize,mat.x)-roundedBox(q-vec2(.5,0.),halfSize,mat.x);
    float dy=roundedBox(q+vec2(0.,.5),halfSize,mat.x)-roundedBox(q-vec2(0.,.5),halfSize,mat.x);
    vec2 normal=normalize(vec2(dx,dy)+vec2(.00001));
    float edgeWidth=max(5.,min(halfSize.x,halfSize.y)*.24);
    float bevel=exp(min(0.,dist)/edgeWidth);
    float bend=(mat.z-1.)*mat.y*bevel;
    // Real displacement of supplied pixels, with a weak thickness-dependent lens.
    vec2 samplePoint=p-normal*bend-q*(.0006*mat.y)*(1.-bevel);
    vec3 rgb=source(samplePoint);
    rgb=mix(rgb,tint.rgb,tint.a);
    float facing=dot(normal,normalize(u_light));
    float rim=exp(-abs(dist+1.1)/1.65);
    float inner=exp(-abs(dist+4.)/5.0);
    rgb+=vec3(.30,.33,.36)*max(0.,facing)*rim;
    rgb-=vec3(.14)*max(0.,-facing)*rim;
    rgb+=vec3(.025)*inner;
    float inside=1.-smoothstep(-.7,.7,dist);
    float shadow=(1.-inside)*exp(-max(0.,dist)/7.)*.17;
    float alpha=(inside+shadow)*mat.w;
    vec3 shaded=mix(vec3(0.),rgb,inside/max(inside+shadow,.0001));
    gl_FragColor=vec4(clamp(shaded,0.,1.)*alpha,alpha);
  }`;
  function color(value){
    if(!/^#[0-9a-f]{6}$/i.test(value))throw new Error('Glass tint needs a six-digit hex color.');
    return [1,3,5].map(i=>parseInt(value.slice(i,i+2),16)/255);
  }
  function create(canvas,options={}){
    const width=options.width||canvas.width,height=options.height||canvas.height;
    if(!(width>0&&height>0))throw new Error('Glass needs a measured canvas.');
    canvas.width=width;canvas.height=height;
    const gl=canvas.getContext('webgl',{alpha:true,premultipliedAlpha:true,antialias:false,preserveDrawingBuffer:true});
    if(!gl)throw new Error('Optical glass requires WebGL; choose an honest alternative material when unavailable.');
    function shader(type,source){const s=gl.createShader(type);gl.shaderSource(s,source);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(s));return s;}
    const vertex=shader(gl.VERTEX_SHADER,VERTEX),fragment=shader(gl.FRAGMENT_SHADER,FRAGMENT),program=gl.createProgram();
    gl.attachShader(program,vertex);gl.attachShader(program,fragment);gl.linkProgram(program);
    if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(program));
    const buffer=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buffer);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,-1,1,1,-1,1,1]),gl.STATIC_DRAW);
    const texture=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,texture);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
    const location=name=>gl.getUniformLocation(program,name),loc={resolution:location('u_resolution'),light:location('u_light'),count:location('u_count'),rect:location('u_rect[0]'),material:location('u_material[0]'),tint:location('u_tint[0]'),scene:location('u_scene')};
    let disposed=false;
    function draw(source,settings={}){
      if(disposed)throw new Error('Glass sampler has been disposed.');
      const lenses=settings.lenses||[];if(lenses.length>4)throw new Error('One sampler supports up to four lenses.');
      const rect=new Float32Array(16),material=new Float32Array(16),tint=new Float32Array(16);
      lenses.forEach((v,i)=>{
        const w=v.width,h=v.height,ior=v.ior===undefined?1.45:v.ior,thickness=v.thickness===undefined?24:v.thickness,opacity=v.opacity===undefined?1:v.opacity;
        if(![v.x,v.y,w,h,ior,thickness,opacity].every(Number.isFinite)||w<=0||h<=0||ior<1||thickness<0||opacity<0||opacity>1)throw new Error('Glass lens geometry/material values are invalid.');
        const radius=Math.max(0,Math.min(v.radius===undefined?Math.min(w,h)*.24:v.radius,Math.min(w,h)/2));
        rect.set([v.x+w/2,v.y+h/2,w,h],i*4);material.set([radius,thickness,ior,opacity],i*4);
        tint.set([...color(v.tint||'#FFFFFF'),Math.min(1,Math.max(0,v.tintStrength||0))],i*4);
      });
      gl.viewport(0,0,width,height);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);gl.useProgram(program);
      gl.bindBuffer(gl.ARRAY_BUFFER,buffer);const attribute=gl.getAttribLocation(program,'a_position');gl.enableVertexAttribArray(attribute);gl.vertexAttribPointer(attribute,2,gl.FLOAT,false,0,0);
      gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,texture);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,true);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);
      if(lenses.length)gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,source);
      gl.uniform1i(loc.scene,0);gl.uniform2f(loc.resolution,width,height);const light=settings.light||[-.7,-.7];gl.uniform2f(loc.light,light[0],light[1]);
      gl.uniform1i(loc.count,lenses.length);gl.uniform4fv(loc.rect,rect);gl.uniform4fv(loc.material,material);gl.uniform4fv(loc.tint,tint);
      gl.drawArrays(gl.TRIANGLES,0,6);return canvas;
    }
    return {draw,dispose(){if(disposed)return;disposed=true;gl.deleteTexture(texture);gl.deleteBuffer(buffer);gl.deleteProgram(program);gl.deleteShader(vertex);gl.deleteShader(fragment);},width,height};
  }
  global.MotionGlass={create,version:'1.0.0',material:'sampled optical refraction; authored video approximation'};
})(typeof window!=='undefined'?window:globalThis);
