## Porto Vela — Voxel Chart № 4

A single self-contained file. Everything is instanced cubes (a hand-rolled voxel builder on Three.js), with a GPU wave shader on the sea so the sun glitter actually moves, a rotating lighthouse beam, billowing sails, a hoisting quayside crane, rowing pilot boat, circling gulls, chimney smoke, and three lighting hours you can switch between. Drag to orbit, scroll to zoom, click the chart pins.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>A Sailing Ship Calling at a Harbor — Voxel Chart № 4</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:ital,wght@0,300;0,400;0,600;1,400&display=swap" rel="stylesheet">
<style>
  :root{
    --ink:#06141c; --ink2:#0a2029;
    --brass:#e2a960; --brass-hi:#f7d9a4; --brass-dim:#7d6339;
    --sail:#f2ece0; --mist:#a9c3c8; --sea:#0f4b5a; --red:#d7503b;
  }
  *{margin:0;padding:0;box-sizing:border-box}
  html,body{height:100%;background:var(--ink);color:var(--sail);
    font-family:"IBM Plex Sans",system-ui,sans-serif;overflow:hidden;-webkit-font-smoothing:antialiased}
  canvas#c{position:fixed;inset:0;display:block;width:100%;height:100%}

  #ui{position:fixed;inset:0;z-index:6;pointer-events:none}
  .panel{
    background:linear-gradient(180deg,rgba(7,22,29,.93),rgba(4,14,20,.86));
    border:1px solid rgba(226,169,96,.26);
    box-shadow:0 20px 46px rgba(0,0,0,.5), inset 0 1px 0 rgba(255,255,255,.05);
    backdrop-filter:blur(7px);
  }
  .mono{font-family:"IBM Plex Mono",ui-monospace,monospace;letter-spacing:.13em;text-transform:uppercase}

  /* ---------- title plate ---------- */
  #plate{position:absolute;top:26px;left:26px;max-width:min(46vw,560px);padding:18px 22px 20px}
  #plate .kick{display:flex;align-items:center;gap:10px;font-size:10px;color:var(--brass);opacity:.9}
  #plate .kick .bar{flex:1;height:1px;background:linear-gradient(90deg,var(--brass-dim),transparent)}
  h1{font-family:"Bebas Neue",Impact,sans-serif;font-weight:400;
     font-size:clamp(38px,5.4vw,72px);line-height:.86;letter-spacing:.012em;margin:12px 0 0;color:#f6f1e6}
  h1 em{font-family:"IBM Plex Sans",serif;font-style:italic;font-weight:300;
     font-size:.42em;letter-spacing:.02em;color:var(--brass);text-transform:none;display:inline-block;
     transform:translateY(-.32em);padding:0 .18em}
  h1 span{display:block;color:#cfe0e2}
  #plate .lede{margin-top:12px;font-size:13.5px;line-height:1.55;font-weight:300;color:#b9cfd3;max-width:42ch}
  #plate .lede b{color:var(--brass-hi);font-weight:600}
  #compass{position:absolute;top:20px;right:18px;width:78px;height:78px;opacity:.85}
  #compass .rose{transition:transform .12s linear}

  /* ---------- control rail ---------- */
  #rail{position:absolute;top:26px;right:26px;width:198px;padding:16px 16px 18px;display:grid;gap:16px}
  .grp .lbl{display:flex;justify-content:space-between;font-size:9.5px;color:var(--brass);opacity:.85;margin-bottom:8px}
  .chips{display:flex;flex-wrap:wrap;gap:6px}
  .chip{font-family:"IBM Plex Mono",monospace;font-size:10px;letter-spacing:.13em;text-transform:uppercase;
    padding:7px 9px;border:1px solid rgba(226,169,96,.22);color:#b9cfd3;background:rgba(255,255,255,.02);
    cursor:pointer;pointer-events:auto;transition:transform .2s cubic-bezier(.2,.8,.2,1),color .2s,border-color .2s,background .2s,box-shadow .2s}
  .chip:hover{color:var(--brass-hi);border-color:rgba(226,169,96,.62);transform:translateY(-1px)}
  .chip.on{background:linear-gradient(180deg,rgba(226,169,96,.26),rgba(226,169,96,.07));
    color:#ffe6bb;border-color:rgba(247,217,164,.7);box-shadow:0 0 16px rgba(226,169,96,.2)}
  .toggle{display:flex;align-items:center;justify-content:space-between;gap:8px;font-size:10px;
    font-family:"IBM Plex Mono",monospace;letter-spacing:.12em;text-transform:uppercase;color:#b9cfd3;
    padding:6px 2px;cursor:pointer;pointer-events:auto;transition:color .2s}
  .toggle:hover{color:var(--brass-hi)}
  .dot{width:26px;height:12px;border:1px solid rgba(226,169,96,.35);position:relative;flex:none}
  .dot::after{content:"";position:absolute;top:1px;left:1px;width:8px;height:8px;background:#5a737b;transition:.24s}
  .toggle.on .dot{border-color:rgba(247,217,164,.75);background:rgba(226,169,96,.16)}
  .toggle.on .dot::after{left:15px;background:var(--brass-hi);box-shadow:0 0 8px var(--brass)}

  /* ---------- readout ---------- */
  #readout{position:absolute;left:26px;bottom:26px;width:310px;padding:14px 16px 15px}
  .row{display:flex;justify-content:space-between;align-items:baseline;padding:5px 0;
    border-bottom:1px dashed rgba(226,169,96,.16);font-size:10.5px}
  .row b{font-family:"IBM Plex Mono",monospace;font-weight:400;letter-spacing:.12em;text-transform:uppercase;color:#7f9aa1}
  .row span{font-family:"IBM Plex Mono",monospace;color:#e7d9bd;letter-spacing:.06em}
  .row span.hot{color:var(--brass-hi)}
  #log{margin-top:11px;display:grid;gap:4px;min-height:66px}
  .logline{font-family:"IBM Plex Mono",monospace;font-size:9.6px;letter-spacing:.05em;color:#8fb0b6;
    opacity:0;transform:translateX(-6px);animation:slidein .5s forwards}
  .logline .t{color:var(--brass);margin-right:8px}
  @keyframes slidein{to{opacity:1;transform:none}}

  /* ---------- hint ---------- */
  #hint{position:absolute;right:26px;bottom:26px;text-align:right;font-size:9.5px;color:#7f9aa1;
    font-family:"IBM Plex Mono",monospace;letter-spacing:.14em;text-transform:uppercase;line-height:1.9}
  #hint em{color:var(--brass);font-style:normal}

  /* ---------- pins ---------- */
  #pins{position:absolute;inset:0}
  .pin{position:absolute;transform:translate(-50%,-50%);pointer-events:auto;cursor:pointer;
    display:flex;align-items:center;gap:0;transition:opacity .3s}
  .pin .ring{width:9px;height:9px;border:1px solid var(--brass-hi);border-radius:50%;position:relative;flex:none;
    box-shadow:0 0 10px rgba(247,217,164,.55)}
  .pin .ring::before{content:"";position:absolute;inset:-8px;border:1px solid rgba(247,217,164,.5);border-radius:50%;
    animation:pulse 2.8s cubic-bezier(.2,.7,.3,1) infinite}
  @keyframes pulse{0%{transform:scale(.5);opacity:.9}70%{transform:scale(1.5);opacity:0}100%{opacity:0}}
  .pin .tag{font-family:"IBM Plex Mono",monospace;font-size:9px;letter-spacing:.16em;text-transform:uppercase;
    color:#ffe6bb;background:rgba(6,18,24,.88);border:1px solid rgba(226,169,96,.4);border-left:none;
    padding:4px 8px 4px 12px;opacity:0;transform:translateX(-8px);transition:.26s cubic-bezier(.2,.8,.2,1);white-space:nowrap}
  .pin:hover .tag{opacity:1;transform:none}
  .pin:hover .ring{background:rgba(247,217,164,.35)}

  /* ---------- vignette ---------- */
  #vig{position:fixed;inset:0;z-index:5;pointer-events:none;
    background:radial-gradient(125% 105% at 52% 42%,transparent 52%,rgba(2,8,12,.62) 100%)}

  /* ---------- veil ---------- */
  #veil{position:fixed;inset:0;z-index:20;background:#041016;display:grid;place-content:center;
    gap:16px;justify-items:center;transition:opacity .9s ease;font-family:"IBM Plex Mono",monospace}
  #veil.gone{opacity:0;pointer-events:none}
  #veil .n{font-family:"Bebas Neue",sans-serif;font-size:14px;letter-spacing:.5em;color:var(--brass)}
  #veil .t{font-size:10px;letter-spacing:.2em;color:#5e7c84;text-transform:uppercase;min-height:14px}
  #veil .track{width:260px;height:2px;background:rgba(226,169,96,.18)}
  #veil .fill{height:100%;width:0%;background:var(--brass);box-shadow:0 0 12px var(--brass);transition:width .25s}
  @media (max-width:860px){#rail{display:none}#readout{width:240px}#plate{max-width:70vw}}
</style>
</head>
<body>
<canvas id="c"></canvas>
<div id="vig"></div>

<div id="ui">
  <div id="pins"></div>

  <header id="plate" class="panel">
    <div class="kick mono"><span>Voxel chart № 4</span><i class="bar"></i><span>Admiralty series</span></div>
    <h1>A Sailing Ship<em>calling at</em><span>a Harbor</span></h1>
    <p class="lede">Golden hour off the mole at <b>Porto Vela</b>. The <b>Meridian</b>, 46 m, three masts,
      out of the north-west — courses furled, topsails drawing, pilot's boat put off from the custom house steps.</p>
    <svg id="compass" viewBox="-50 -50 100 100">
      <g class="rose" id="rose">
        <circle r="34" fill="none" stroke="#7d6339" stroke-width="1"/>
        <circle r="26" fill="none" stroke="rgba(226,169,96,.28)" stroke-width=".6"/>
        <path d="M0,-34 L5,0 L0,34 L-5,0 Z" fill="#d7503b"/>
        <path d="M-34,0 L0,-5 L34,0 L0,5 Z" fill="#cfe0e2" opacity=".55"/>
        <text x="0" y="-38" fill="#f7d9a4" font-size="9" font-family="IBM Plex Mono" text-anchor="middle">N</text>
      </g>
    </svg>
  </header>

  <aside id="rail" class="panel">
    <div class="grp">
      <div class="lbl mono"><span>Viewpoint</span><span id="viewName">Approach</span></div>
      <div class="chips" id="views"></div>
    </div>
    <div class="grp">
      <div class="lbl mono"><span>Hour</span><span id="lightName">Golden</span></div>
      <div class="chips" id="lights"></div>
    </div>
    <div class="grp">
      <div class="lbl mono"><span>Motion</span></div>
      <div class="toggle on" data-t="orbit"><span>Auto orbit</span><i class="dot"></i></div>
      <div class="toggle on" data-t="swell"><span>Sea swell</span><i class="dot"></i></div>
      <div class="toggle on" data-t="pins"><span>Chart pins</span><i class="dot"></i></div>
    </div>
  </aside>

  <div id="readout" class="panel">
    <div class="row"><b>Harbor time</b><span id="clock" class="hot">17:24</span></div>
    <div class="row"><b>Wind</b><span id="wind">NNW 11 kn</span></div>
    <div class="row"><b>Swell</b><span id="swell">0.8 m</span></div>
    <div class="row"><b>Tide</b><span id="tide">flood +1.2 m</span></div>
    <div class="row"><b>Vessel</b><span id="vessel">Meridian · 46 m</span></div>
    <div id="log"></div>
  </div>

  <div id="hint">Drag <em>orbit</em> · Scroll <em>zoom</em> · Right-drag <em>pan</em> · Click <em>pins</em></div>
</div>

<div id="veil">
  <div class="n">PORTO&nbsp;VELA</div>
  <div class="track"><div class="fill" id="bar"></div></div>
  <div class="t" id="step">surveying the approaches…</div>
</div>

<script type="importmap">
{ "imports": { "three": "https://cdn.jsdelivr.net/npm/three@0.161.0/build/three.module.js" } }
</script>
<script type="module">
import * as THREE from 'three';

/* ===================================================================
   0 · helpers
=================================================================== */
const clamp=(v,a,b)=>v<a?a:v>b?b:v;
const lerp=(a,b,t)=>a+(b-a)*t;
const smoothstep=(a,b,x)=>{const t=clamp((x-a)/(b-a),0,1);return t*t*(3-2*t);};
const frac=n=>n-Math.floor(n);
function h2(x,y){return frac(Math.sin(x*127.1+y*311.7)*43758.5453);}
function h3(x,y,z){return frac(Math.sin(x*127.19+y*260.31+z*74.77)*37129.17);}
function noise2(x,y){
  const xi=Math.floor(x),yi=Math.floor(y),xf=x-xi,yf=y-yi;
  const u=xf*xf*(3-2*xf),v=yf*yf*(3-2*yf);
  return lerp(lerp(h2(xi,yi),h2(xi+1,yi),u),lerp(h2(xi,yi+1),h2(xi+1,yi+1),u),v);
}
function fbm(x,y){let s=0,a=.5,f=1;for(let i=0;i<4;i++){s+=a*noise2(x*f,y*f);a*=.5;f*=2;}return s*1.06;}

const _m=new THREE.Matrix4(),_p=new THREE.Vector3(),_q=new THREE.Quaternion(),_s=new THREE.Vector3();
const _qy=new THREE.Quaternion(),YAXIS=new THREE.Vector3(0,1,0);
const cCache=new Map();
function base(hex){let c=cCache.get(hex);if(!c){c=new THREE.Color(hex);cCache.set(hex,c);}return c;}
const GRAY=t=>({r:t,g:t,b:t});

/* ===================================================================
   1 · voxel builder  (one draw call per Builder)
=================================================================== */
class Builder{
  constructor(){this.mats=[];this.rgb=[];this.n=0;}
  add(x,y,z,sx,sy,sz,col,quat,jit=1){
    if(sx<=0||sy<=0||sz<=0)return;
    _m.compose(_p.set(x,y,z),quat||_q.identity(),_s.set(sx,sy,sz));
    _m.toArray(this.mats,this.mats.length);
    const c=base(col),j=(.9+.2*h3(Math.round(x*3),Math.round(y*3),Math.round(z*3)))*jit;
    this.rgb.push(c.r*j,c.g*j,c.b*j);this.n++;
  }
  vox(x,y,z,hex,jit){this.add(x,y,z,1,1,1,base(hex),null,jit);}
  slab(x,y,z,sx,sy,sz,hex,quat,jit){this.add(x,y,z,sx,sy,sz,base(hex),quat,jit);}
  fill(x0,y0,z0,x1,y1,z1,hex,jit=1){
    const ax=Math.ceil(Math.min(x0,x1)),bx=Math.floor(Math.max(x0,x1));
    const ay=Math.ceil(Math.min(y0,y1)),by=Math.floor(Math.max(y0,y1));
    const az=Math.ceil(Math.min(z0,z1)),bz=Math.floor(Math.max(z0,z1));
    for(let x=ax;x<=bx;x++)for(let y=ay;y<=by;y++)for(let z=az;z<=bz;z++){
      if(x>ax&&x<bx&&y>ay&&y<by&&z>az&&z<bz)continue;      // hollow shell
      this.add(x,y,z,1,1,1,base(hex),null,jit);
    }
  }
  rod(a,b,th,hex){
    const d=new THREE.Vector3().subVectors(b,a);const L=d.length();if(L<.01)return;
    const q=new THREE.Quaternion().setFromUnitVectors(YAXIS,d.clone().normalize());
    const mid=new THREE.Vector3().addVectors(a,b).multiplyScalar(.5);
    this.add(mid.x,mid.y,mid.z,th,L,th,base(hex),q);
  }
  cylinder(cx,cz,y0,y1,r,hex,shrink=0,ring=true){
    for(let y=y0;y<=y1;y++){
      const rr=Math.max(.6,r-(r-shrink)*((y-y0)/Math.max(1,y1-y0)));
      const ri=Math.ceil(rr);
      for(let dx=-ri;dx<=ri;dx++)for(let dz=-ri;dz<=ri;dz++){
        const d=Math.hypot(dx,dz),cheb=Math.max(Math.abs(dx),Math.abs(dz));
        if(d>rr+.3||cheb>rr*.96)continue;
        if(ring&&!(d>rr-1.05))continue;
        this.add(cx+dx,y,cz+dz,1,1,1,base(hex),null,1);
      }
    }
  }
  mesh(mat,cast=false,recv=false){
    if(!this.n)return null;
    const g=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),mat,this.n);
    const c=new THREE.Color();
    for(let i=0;i<this.n;i++){_m.fromArray(this.mats,i*16);g.setMatrixAt(i,_m);
      c.setRGB(this.rgb[i*3],this.rgb[i*3+1],this.rgb[i*3+2],THREE.LinearSRGBColorSpace);g.setColorAt(i,c);}
    g.instanceMatrix.needsUpdate=true;if(g.instanceColor)g.instanceColor.needsUpdate=true;
    g.castShadow=cast;g.receiveShadow=recv;g.frustumCulled=false;
    return g;
  }
}

/* ===================================================================
   2 · renderer / camera / orbit rig
=================================================================== */
const canvas=document.getElementById('c');
const renderer=new THREE.WebGLRenderer({canvas,antialias:true,powerPreference:'high-performance'});
renderer.setPixelRatio(Math.min(devicePixelRatio,1.75));
renderer.setSize(innerWidth,innerHeight);
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=THREE.PCFSoftShadowMap;
renderer.toneMapping=THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure=1.16;

const scene=new THREE.Scene();
scene.fog=new THREE.FogExp2(0xd6ad84,0.0031);
const camera=new THREE.PerspectiveCamera(42,innerWidth/innerHeight,.5,3200);

const cam ={r:214,th:-.86,ph:1.12,tx:22,ty:13,tz:4};
const want={r:214,th:-.86,ph:1.12,tx:22,ty:13,tz:4};
let dragging=false,mode='rot',autoOrbit=true,showPins=true,swellOn=true;

const pointers=new Map();let lastX=0,lastY=0,pinch=0;
canvas.addEventListener('contextmenu',e=>e.preventDefault());
canvas.addEventListener('pointerdown',e=>{
  canvas.setPointerCapture(e.pointerId);pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
  dragging=true;mode=(e.button===2||e.shiftKey)?'pan':'rot';lastX=e.clientX;lastY=e.clientY;
  canvas.style.cursor='grabbing';
});
canvas.addEventListener('pointermove',e=>{
  if(!pointers.has(e.pointerId))return;pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
  if(pointers.size>1){
    const p=[...pointers.values()];const d=Math.hypot(p[0].x-p[1].x,p[0].y-p[1].y);
    if(pinch)want.r=clamp(want.r*(pinch/d),22,560);pinch=d;return;
  }
  if(!dragging)return;
  const dx=e.clientX-lastX,dy=e.clientY-lastY;lastX=e.clientX;lastY=e.clientY;
  if(mode==='pan'){
    const k=cam.r*.0016;
    const right=new THREE.Vector3().setFromMatrixColumn(camera.matrix,0);
    const up=new THREE.Vector3().setFromMatrixColumn(camera.matrix,1);
    want.tx-=right.x*dx*k; want.tz-=right.z*dx*k;
    want.ty=clamp(want.ty+dy*k,-4,60);
  }else{
    want.th-=dx*.0055; want.ph=clamp(want.ph-dy*.0045,.16,1.44);
  }
});
function endPtr(e){pointers.delete(e.pointerId);if(pointers.size<2)pinch=0;if(!pointers.size){dragging=false;canvas.style.cursor='';}}
canvas.addEventListener('pointerup',endPtr);canvas.addEventListener('pointercancel',endPtr);
canvas.addEventListener('wheel',e=>{e.preventDefault();want.r=clamp(want.r*Math.exp(e.deltaY*.0011),22,560);},{passive:false});

function updateCam(dt){
  if(autoOrbit&&!dragging)want.th+=dt*.033;
  const k=1-Math.pow(.0025,dt);
  for(const key of['r','th','ph','tx','ty','tz'])cam[key]=lerp(cam[key],want[key],k);
  const sp=Math.sin(cam.ph),cp=Math.cos(cam.ph);
  camera.position.set(cam.tx+cam.r*sp*Math.sin(cam.th),Math.max(2.5,cam.ty+cam.r*cp),cam.tz+cam.r*sp*Math.cos(cam.th));
  camera.lookAt(cam.tx,cam.ty,cam.tz);
}

/* ===================================================================
   3 · lights · sky · lighting "hours"
=================================================================== */
const shadowTarget=new THREE.Vector3(28,8,-4);
const sun=new THREE.DirectionalLight(0xffe0b0,2.5);
sun.target.position.copy(shadowTarget);
sun.castShadow=true;
sun.shadow.mapSize.set(2048,2048);
sun.shadow.camera.left=-150;sun.shadow.camera.right=150;
sun.shadow.camera.top=150;sun.shadow.camera.bottom=-150;
sun.shadow.camera.near=40;sun.shadow.camera.far=760;
sun.shadow.bias=-0.0006;sun.shadow.normalBias=.55;
scene.add(sun,sun.target);
const hemi=new THREE.HemisphereLight(0xa6cbe0,0x2a4a4c,.62);scene.add(hemi);
const rimLight=new THREE.DirectionalLight(0x74a8d8,.35);rimLight.position.set(120,70,180);scene.add(rimLight);

const skyU={uSun:{value:new THREE.Vector3(-.7,.28,-.42)},uZen:{value:new THREE.Color(0x2f74a4)},
  uHor:{value:new THREE.Color(0xffc489)},uSunCol:{value:new THREE.Color(0xffe3bb)},uNight:{value:0},uTime:{value:0}};
const sky=new THREE.Mesh(new THREE.SphereGeometry(1600,36,20),new THREE.ShaderMaterial({
  uniforms:skyU,side:THREE.BackSide,depthWrite:false,fog:false,
  vertexShader:`varying vec3 vD;void main(){vD=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
  fragmentShader:`
  uniform vec3 uSun,uZen,uHor,uSunCol;uniform float uNight,uTime;varying vec3 vD;
  float hs(vec3 p){return fract(sin(dot(p,vec3(12.9898,78.233,37.719)))*43758.5453);}
  void main(){
    vec3 d=normalize(vD);
    float t=pow(clamp(d.y*1.02+.055,0.,1.),.62);
    vec3 col=mix(uHor,uZen,t);
    float sd=max(dot(d,normalize(uSun)),0.);
    col+=uSunCol*(pow(sd,7.)*.30+pow(sd,64.)*.55);
    float disc=smoothstep(.9982,.99925,sd);
    col=mix(col,vec3(1.,.97,.9)*1.7,disc*step(.0,uSun.y));
    col=mix(col,uHor*.55,smoothstep(.0,-.22,d.y));
    float st=0.;
    vec3 g=floor(d*190.);
    float n=hs(g);
    if(n>.9962){st=step(.4,fract(n*91.7))*(.55+.45*sin(uTime*1.9+n*54.));}
    col+=vec3(.86,.92,1.)*st*uNight*smoothstep(.02,.34,d.y);
    gl_FragColor=vec4(col,1.);
  }`
}));
sky.frustumCulled=false;scene.add(sky);

const PRESETS={
  golden:{sun:[-.78,.24,-.34],sunC:0xffd7a0,sunI:2.7,hemiS:0xa9cfe2,hemiG:0x2f4b48,hemiI:.62,
    zen:0x2e74a6,hor:0xffc07e,sunCol:0xffe1b4,fog:0xd3a87f,fogD:.0030,sea:0x1c7078,spec:0xffe0b4,
    shin:70,night:0,lamp:.18,exp:1.16,rimC:0x8fbde8,rimI:.35},
  blue:{sun:[-.62,.07,-.5],sunC:0xff9d72,sunI:1.05,hemiS:0x4a6ea0,hemiG:0x1b2c3c,hemiI:.55,
    zen:0x143055,hor:0xe07a5c,sunCol:0xffb98a,fog:0x607096,fogD:.0036,sea:0x18465e,spec:0xffc9a8,
    shin:110,night:.42,lamp:.85,exp:1.05,rimC:0x5f86c4,rimI:.3},
  night:{sun:[.42,.52,-.55],sunC:0xa8c6ff,sunI:.5,hemiS:0x24406b,hemiG:0x0c1a26,hemiI:.36,
    zen:0x061225,hor:0x1b3550,sunCol:0x9fc0ee,fog:0x0d1c2c,fogD:.0034,sea:0x0a2a40,spec:0xbcd8ff,
    shin:150,night:1,lamp:1.15,exp:1.0,rimC:0x35547f,rimI:.22}
};
let preset='golden';
const cur={dir:new THREE.Vector3(-.78,.24,-.34),sunC:new THREE.Color(0xffd7a0),sunI:2.7,
  hemiS:new THREE.Color(0xa9cfe2),hemiG:new THREE.Color(0x2f4b48),hemiI:.62,
  zen:new THREE.Color(0x2e74a6),hor:new THREE.Color(0xffc07e),sunCol:new THREE.Color(0xffe1b4),
  fog:new THREE.Color(0xd3a87f),fogD:.0030,sea:new THREE.Color(0x1c7078),spec:new THREE.Color(0xffe0b4),
  shin:70,night:0,lamp:.18,exp:1.16,rimC:new THREE.Color(0x8fbde8),rimI:.35};
const _c=new THREE.Color(),_v=new THREE.Vector3();
function tickPreset(dt){
  const p=PRESETS[preset],k=1-Math.pow(.004,dt);
  cur.dir.lerp(_v.set(p.sun[0],p.sun[1],p.sun[2]),k).normalize();
  cur.sunC.lerp(_c.set(p.sunC),k);cur.sunI=lerp(cur.sunI,p.sunI,k);
  cur.hemiS.lerp(_c.set(p.hemiS),k);cur.hemiG.lerp(_c.set(p.hemiG),k);cur.hemiI=lerp(cur.hemiI,p.hemiI,k);
  cur.zen.lerp(_c.set(p.zen),k);cur.hor.lerp(_c.set(p.hor),k);cur.sunCol.lerp(_c.set(p.sunCol),k);
  cur.fog.lerp(_c.set(p.fog),k);cur.fogD=lerp(cur.fogD,p.fogD,k);
  cur.sea.lerp(_c.set(p.sea),k);cur.spec.lerp(_c.set(p.spec),k);cur.shin=lerp(cur.shin,p.shin,k);
  cur.night=lerp(cur.night,p.night,k);cur.lamp=lerp(cur.lamp,p.lamp,k);
  cur.exp=lerp(cur.exp,p.exp,k);cur.rimC.lerp(_c.set(p.rimC),k);cur.rimI=lerp(cur.rimI,p.rimI,k);
  sun.position.copy(cur.dir).multiplyScalar(340).add(shadowTarget);
  sun.color.copy(cur.sunC);sun.intensity=cur.sunI;
  hemi.color.copy(cur.hemiS);hemi.groundColor.copy(cur.hemiG);hemi.intensity=cur.hemiI;
  rimLight.color.copy(cur.rimC);rimLight.intensity=cur.rimI;
  scene.fog.color.copy(cur.fog);scene.fog.density=cur.fogD;
  skyU.uSun.value.copy(cur.dir);skyU.uZen.value.copy(cur.zen);skyU.uHor.value.copy(cur.hor);
  skyU.uSunCol.value.copy(cur.sunCol);skyU.uNight.value=cur.night;
  renderer.toneMappingExposure=cur.exp;
  if(waterMat){waterMat.color.copy(cur.sea);waterMat.specular.copy(cur.spec);waterMat.shininess=cur.shin;}
  if(coarseMat){coarseMat.color.copy(cur.sea);coarseMat.specular.copy(cur.spec);coarseMat.shininess=cur.shin*.6;}
  if(glowMat)glowMat.color.setRGB(1.05*cur.lamp,.86*cur.lamp,.62*cur.lamp);
  for(const s of glowSprites)s.material.opacity=clamp(cur.lamp*1.05,0,1.15)*(s.userData.f??1);
}

/* ===================================================================
   4 · materials
=================================================================== */
const matRock =new THREE.MeshLambertMaterial();
const matCity =new THREE.MeshLambertMaterial();
const matFar  =new THREE.MeshLambertMaterial();
const matShip =new THREE.MeshLambertMaterial();
const matSail =new THREE.MeshLambertMaterial({side:THREE.DoubleSide});
const matRope =new THREE.MeshLambertMaterial();
const glowMat =new THREE.MeshBasicMaterial({color:0x2a2118});
const matFoam =new THREE.MeshBasicMaterial({color:0xeaf4f2,transparent:true,opacity:.5,depthWrite:false});
const matSmoke=new THREE.MeshBasicMaterial({color:0xffffff,transparent:true,opacity:.42,depthWrite:false});
const matBird =new THREE.MeshLambertMaterial();
const matBeam =new THREE.MeshBasicMaterial({transparent:true,opacity:.2,depthWrite:false,
  blending:THREE.AdditiveBlending,side:THREE.DoubleSide});

function waterMaterial(scale,amp){
  const m=new THREE.MeshPhongMaterial({color:0x1c7078,specular:0xffe0b4,shininess:70});
  m.onBeforeCompile=sh=>{
    sh.uniforms.uTime=waterU.uTime;sh.uniforms.uAmp={value:amp};sh.uniforms.uWL={value:scale};
    sh.vertexShader=`uniform float uTime;uniform float uAmp;uniform float uWL;
      float wv(vec2 ip){vec2 p=ip*uWL;
        return uAmp*(sin(uTime*.62+p.x*.16+p.y*.10)*.30
                    +sin(uTime*1.05-p.x*.07+p.y*.20)*.20
                    +sin(uTime*1.72+p.x*.41-p.y*.13)*.10);}
      `+sh.vertexShader
      .replace('#include <begin_vertex>',`vec3 transformed=vec3(position);
        #ifdef USE_INSTANCING
          transformed.y+=wv(instanceMatrix[3].xz)*(swell);
        #endif`)
      .replace('#include <beginnormal_vertex>',`vec3 objectNormal=vec3(normal);
        #ifdef USE_INSTANCING
        if(normal.y>.5){vec2 ip=instanceMatrix[3].xz;
          float hl=wv(ip-vec2(1.,0.))-wv(ip+vec2(1.,0.));
          float hd=wv(ip-vec2(0.,1.))-wv(ip+vec2(0.,1.));
          objectNormal=normalize(vec3((hl-hl*.05+hl)*.5*.5+hl*.5,1.,hd*.5));
          objectNormal=normalize(vec3(hl*.5,1.,hd*.5));}
        #endif`);
  };
  m.defines={};return m;
}
const waterU={uTime:{value:0}};
const swellU={value:1};
function patchSwell(m){
  const orig=m.onBeforeCompile;
  m.onBeforeCompile=sh=>{sh.uniforms.swell=swellU;orig(sh);};
}
const waterMat=waterMaterial(1,1),coarseMat=waterMaterial(.3,2.4);
patchSwell(waterMat);patchSwell(coarseMat);

/* ===================================================================
   5 · world constants + terrain field
=================================================================== */
const QUAIX=27,QUAY_Y=7,QUAY_IN=44,MAP_Z=96,FAR_X=112;
let USE_PADS=false;
const PADS=[];
const HILLS=[{x:84,z:-6,rx:30,rz:34,a:17},{x:46,z:-80,rx:24,rz:20,a:13},
  {x:54,z:78,rx:26,rz:22,a:12},{x:100,z:34,rx:24,rz:30,a:10},{x:62,z:26,rx:28,rz:26,a:5}];
function landEdge(z){const t=Math.abs(z);if(t<=62)return QUAIX;return QUAIX-(t-62)*2.1;}
function inRegion(x,z){if(Math.abs(z)>MAP_Z||x>FAR_X)return false;return x>=landEdge(z);}
function padAt(x,z){for(const p of PADS)if(x>=p.x0&&x<=p.x1&&z>=p.z0&&z<=p.z1)return p.y;return null;}
function terrainH(x,z){
  if(!inRegion(x,z))return -99;
  const t=Math.abs(z),e=landEdge(z);
  let h=5+smoothstep(0,26,x-e)*13;
  for(const g of HILLS){const dx=(x-g.x)/g.rx,dz=(z-g.z)/g.rz;h+=g.a*Math.exp(-(dx*dx+dz*dz));}
  h+=(fbm(x*.05,z*.05)-.5)*8;
  if(t<=62){
    if(x<QUAY_IN)h=QUAY_Y;
    else if(x<QUAY_IN+11)h=lerp(QUAY_Y,h,(x-QUAY_IN)/11);
  }
  const rim=Math.min(1-smoothstep(MAP_Z-17,MAP_Z,t),1-smoothstep(FAR_X-15,FAR_X,x));
  h=h*rim-6*(1-rim);
  if(USE_PADS){const p=padAt(x,z);if(p!==null)h=p;}
  return Math.round(h);
}

/* ===================================================================
   6 · ocean
=================================================================== */
function buildOcean(){
  const F=new Builder(),C=new Builder(),R=76;
  for(let x=-R;x<=R;x++)for(let z=-R;z<=R;z++){
    const d=Math.hypot(x+6,z);
    let g=lerp(1.12,.70,smoothstep(14,150,d));
    g*=.96+.09*h2(x*1.7,z*3.1);
    if(Math.abs(x)<70&&Math.abs(z)<66)g*=lerp(1.06,.94,smoothstep(20,80,Math.abs(x-24)));
    F.add(x+.5,0,z+.5,1,1,1,GRAY(g),null,1);
  }
  for(let cx=-412;cx<=412;cx+=8)for(let cz=-412;cz<=412;cz+=8){
    if(Math.max(Math.abs(cx+4),Math.abs(cz+4))<60.5)continue;
    const d=Math.hypot(cx,cz);
    let g=lerp(.86,.66,smoothstep(120,420,d));
    g*=.95+.08*h2(cx*.13,cz*.29);
    C.add(cx+4,-1.5,cz+4,8,8,8,GRAY(g),null,1);
  }
  const mf=F.mesh(waterMat,false,true);mf.name='seaF';scene.add(mf);
  const mc=C.mesh(coarseMat,false,true);scene.add(mc);
}

/* far mountains — chunky LOD silhouettes */
function buildFarLands(){
  const B=new Builder(),S=4;
  const ranges=[{x:200,z:-120,n:9,r:70,a:70},{x:236,z:60,n:8,r:80,a:56},{x:150,z:-190,n:7,r:74,a:48},{x:160,z:190,n:6,r:70,a:40}];
  for(const rg of ranges)for(let i=0;i<rg.n;i++){
    const px=rg.x+(h2(i,rg.z)-.5)*rg.r*1.5, pz=rg.z+(h2(rg.x,i)-.5)*rg.r*1.4;
    const hh=18+rg.a*(.45+.55*h2(i*3.1,px*.07));
    for(let x=-10;x<=10;x++)for(let z=-10;z<=10;z++){
      const d=Math.hypot(x,z)/10;if(d>1)continue;
      const top=Math.round(hh*(1-d*d*.92)/(S));
      for(let y=0;y<=top;y++)B.add(px+x*S,y*S-4,pz+z*S,S,S,S,base(y*0+ (y>hh*.55?'#6b7d92':'#54687e')),null,1);
    }
  }
  const m=B.mesh(matFar,false,false);scene.add(m);
}

/* ===================================================================
   7 · terrain
=================================================================== */
const SMOOTH=['#4f7b47','#5b8a4f','#6d9455','#446b3f','#7a9a5b'];
const ROCK=['#78705f','#877e6c','#6a6357','#948a79'];
const STONE=['#7d766b','#8a8377','#6c665d','#948a7c','#82796c'];
function buildTerrain(){
  const B=new Builder();
  for(let x=Math.ceil(landEdge(-MAP_Z));x<=FAR_X;x++){
    for(let z=-MAP_Z;z<=MAP_Z;z++){
      if(!inRegion(x,z))continue;
      const h=terrainH(x,z);if(h<0)continue;
      const nearWater=!inRegion(x-1,z)||!inRegion(x+1,z)||!inRegion(x,z-1)||!inRegion(x,z+1)||terrainH(x-1,z)<0||terrainH(x+1,z)<0||terrainH(x,z-1)<0||terrainH(x,z+1)<0;
      const bot=nearWater?-2:Math.max(-1,h-3);
      // surface shade
      let col;
      const quayZone=(Math.abs(z)<=62&&x<QUAY_IN+2);
      const road=(Math.abs(z)<=62&&x>=QUAIX+2&&x<=QUAIX+6);
      if(quayZone)col=road?(h3(x,1,z)>.5?'#6f6a5f':'#7b7468'):(h3(x*.7,z*1.3,2)>.5?'#7a7367':'#837c6e');
      else if(h<=2)col=h3(x,z,0)>.5?'#c8b189':'#b8a279';
      else if(h>26)col=ROCK[(Math.abs(x+z)*3)%4|0];
      else{
        const slope=Math.abs(terrainH(x+1,z)-h)+Math.abs(terrainH(x,z+1)-h);
        col=slope>3?ROCK[(Math.abs(x*3+z)*5)%4|0]:SMOOTH[(Math.abs(x*7+z*11)*3)%5|0];
      }
      const ao=1-clamp((h-Math.min(terrainH(x-1,z),terrainH(x+1,z),terrainH(x,z-1),terrainH(x,z+1)))/7,0,1)*.2;
      for(let y=h;y>=bot;y--)B.add(x,y,z,1,1,1,base(col),null,ao*(y===h?1:.92));
    }
  }
  const m=B.mesh(matRock,false,true);scene.add(m);
}

/* ===================================================================
   8 · quay, mole, lighthouse, pier, islet
=================================================================== */
function stoneVox(B,x,y,z){
  B.add(x,y,z,1,1,1,base(STONE[(Math.abs(x*5+y*3+z*7)*3)%5|0]),null,(y<=1?.72:1));
}
function buildQuayWall(){
  const B=new Builder();
  for(let z=-62;z<=62;z++)for(let x=24;x<=26;x++)for(let y=-4;y<=6;y++)stoneVox(B,x,y,z);
  for(let z=-62;z<=62;z++){for(let x=23;x<=27;x++){B.add(x,7,z,1,1,1,base('#9b9284'),null,1);}
    if(h2(z*.7,3)>.72)for(let x=23;x<=28;x++)B.add(x,6,z,1,1,1,base('#7f7768'),null,1);}
  // water gate + steps down to the sea at z = -22
  for(let s=0;s<7;s++){for(let x=20+s;x<=26;x++)B.add(x,7-s,(-23)+s? -22+0:0,1,1,1,base('#8b8375'),null,1);}
  for(let s=0;s<7;s++){for(let z=-25;z<=-19;z++)B.add(26-s,7-s,z,1,1,1,base('#8b8375'),null,1);}
  // iron rings + ladders
  for(let z=-56;z<=56;z+=9){B.add(23.4,4,z,.4,.4,.4,base('#3a3f42'),null,1);}
  for(let z=-40;z<=40;z+=25){for(let y=1;y<=6;y++)B.add(23.5,y,z,1,.16,.16,base('#4a4a48'),null,1);}
  const m=B.mesh(matCity,true,true);scene.add(m);
}
const lampPosts=[],smokePts=[];
function lamp(B,x,y,z,lit=true){
  B.slab(x,y+2.5,z,.5,5,.5,'#3b3a38');
  B.slab(x,y+5.4,z,1.4,1.4,1.4,'#4d4a44');
  B.slab(x,y+6.4,z,.9,.9,.9,'#f3d7a0');
  if(lit){lampPosts.push([x,y+6.4,z]);G.add(x,y+6.4,z,1.1,1.1,1.1,base('#ffcf8c'),null,1);}
}
let G; // shared glow builder
const glowSprites=[];
function buildFurniture(){
  const B=new Builder(),E=new Builder();
  // bollards
  for(let z=-58;z<=58;z+=8){B.slab(24.5,8.6,z,.9,2.2,.9,'#3f3a34');B.slab(24.5,9.8,z,1.2,.5,1.2,'#57503f');
    G.add(24.5,10.2,z,.5,.4,.5,base('#c9a86e'),null,1);}
  // capstan & cannons on the quay
  B.slab(31,8,10,2.6,2,2.6,'#7a5b3b');B.slab(31,9.4,10,3.6,.6,3.6,'#8d6a45');
  for(let i=0;i<4;i++){const a=i/4*Math.PI*2;B.slab(31+Math.cos(a)*2.4,9.9,10+Math.sin(a)*2.4,.5,.5,3,'#6f5236',new THREE.Quaternion().setFromAxisAngle(YAXIS,-a));}
  // crates, barrels, nets, sacks
  for(let i=0;i<52;i++){
    const z=-58+h2(i,7)*116,x=28+h2(i*3,11)*13;
    if(Math.abs(z+22)<5)continue;
    const r=h2(i*5,2);
    if(r<.4){const s=1.4+h2(i,3)*1.2;B.slab(x,7.5+s/2,z,s,s,s,r>.2?'#8a6642':'#6f5335');
      B.slab(x,7.5+s,z,s*1.02,.22,s*1.02,'#5b4530');}
    else if(r<.68){const s=1.6;B.slab(x,7.5+s/2,z,s,s*.9,s,'#7a583a');
      B.slab(x,7.5+s*.32,z,s*1.04,.3,s*1.04,'#4b3826');B.slab(x,7.5+s*.74,z,s*1.04,.3,s*1.04,'#4b3826');}
    else{for(let k=0;k<5;k++)B.add(x+(h2(i+k,4)-.5)*2.4,7.3,z+(h2(i,5+k)-.5)*2.4,1.6,.5,1.6,'#5e6a60');}
  }
  // fish-drying racks near the south end
  for(let z=46;z<=58;z+=3){B.slab(29,9.5,z,.35,5,.35,'#6d5539');B.slab(33,9.5,z,.35,5,.35,'#6d5539');
    for(let k=0;k<6;k++)B.add(29.6+k*.6,8.6,z,.4,1.2,.3,'#9aa39a');}
  // lamp posts
  for(let z=-54;z<=54;z+=13)lamp(B,26.5,7.5,z,true);
  for(let z=-46;z<=46;z+=17)lamp(B,37,7.5,z,true);
  // mooring lines to the moored ketch
  B.rod(new THREE.Vector3(24.5,9.5,18),new THREE.Vector3(21,6.2,20),.22,'#8a7a5c');
  B.rod(new THREE.Vector3(24.5,9.5,30),new THREE.Vector3(21,6.2,28),.22,'#8a7a5c');
  scene.add(B.mesh(matCity,true,true));
  const gm=E.mesh(glowMat,false,false);if(gm)scene.add(gm);
}

function buildMole(){
  const B=new Builder();
  for(let x=-4;x<=27;x++){
    const zc=-60+Math.sin((x+4)*.05)*1.2;
    for(let z=Math.round(zc-5);z<=Math.round(zc+5);z++){
      for(let y=-4;y<=5;y++){
        if(y===5&&z>Math.round(zc-3)&&z<Math.round(zc+3)){B.add(x,y,z,1,1,1,base('#8d8578'),null,1);continue;}
        stoneVox(B,x,y,z);
      }
      B.add(x,6,Math.round(zc-4),1,1.2,1,base('#6f685e'),null,1);
      B.add(x,6,Math.round(zc+4),1,1.2,1,base('#6f685e'),null,1);
    }
    if((x+4)%9===0)lamp(B,x,6,Math.round(zc));
  }
  // rubble apron toward the sea
  for(let x=-6;x<=27;x+=1)for(let z=-70;z<-63;z++){if(h2(x,z)>.42)B.add(x,-1+Math.round(h2(x*2,z)*2),z,1.6,1.6,1.6,'#5f5a52');}
  scene.add(B.mesh(matCity,true,true));
}
let beamG;
function buildLighthouse(){
  const B=new Builder(),E=new Builder(),X=-3,Z=-60;
  B.fill(X-6,4,Z-6,X+6,6,Z+6,'#77705f');
  B.cylinder(X,Z,6,26,4.4,'#eae4d6',2.6);
  for(let band=0;band<2;band++){const y=11+band*7;B.cylinder(X,Z,y,y+3,4.2-band*.5,'#c4553f',0,false);}
  B.cylinder(X,Z,26,27,5.4,'#4b4740',0,false);
  for(let a=0;a<16;a++){const t=a/16*Math.PI*2;B.add(X+Math.cos(a)*5.2,27.6,Z+Math.sin(a)*5.2,.4,1,.4,'#3f3b35');}
  B.cylinder(X,Z,28,31,3.6,'#2f3a3e',0,false);
  for(let y=28;y<=31;y++)for(let a=0;a<12;a++){const t=a/12*Math.PI*2;
    E.add(X+Math.cos(t)*3.2,y,Z+Math.sin(t)*3.2,1.3,1.1,1.3,base('#ffd79a'),new THREE.Quaternion().setFromAxisAngle(YAXIS,-t),1);}
  B.cylinder(X,Z,32,34,3.8,'#c9c2b2',1,false);B.add(X,35,Z,2,2,2,'#b4553f');
  B.rod(new THREE.Vector3(X,35,Z),new THREE.Vector3(X,39,Z),.4,'#5c564c');
  // keeper's cottage
  B.fill(X+8,7,Z-5,X+15,11,Z+3,'#e2d6bd');B.fill(X+7,11,Z-6,X+16,11,Z+4,'#9a4a38');
  for(let i=-4;i<=2;i++){B.fill(X+7,12+i,Z+i,X+16,12+i,Z+i,'#8a4234');}
  B.fill(X+10,12,Z-1,X+11,15,Z,'#8f8577');smokePts.push([X+10.5,15.5,Z]);
  E.add(X+9.5,9,Z-5.2,1.4,1.6,1,base('#ffcd8a'));E.add(X+13.5,9,Z-5.2,1.4,1.6,1,base('#ffcd8a'));
  scene.add(B.mesh(matCity,true,true));
  const g=E.mesh(glowMat,false,false);if(g)scene.add(g);
  // rotating beam
  const BB=new Builder();
  for(let side=0;side<2;side++){
    for(let i=0;i<26;i++){
      const d=2+i*2.6,s=.9+i*.42,f=Math.pow(1-i/26,1.7);
      const a=side*Math.PI;
      BB.add(X+Math.cos(a)*d,30,s===0?0:Z+Math.sin(a)*d,s,s,s*s*1.4,GRAY(2.1*f),null,1);
      BB.add(X+Math.cos(a)*d,30,Z+Math.sin(a)*d,s,s,s*1.5,GRAY(1.6*f),null,1);
    }
  }
  const bm=BB.mesh(matBeam,false,false);
  beamG=new THREE.Group();beamG.add(bm);scene.add(beamG);
  addGlow(X,30,Z,46,0xffd79a,1.2);addGlow(X,30,Z,20,0xfff0cf,.9);
}
function buildSouthPier(){
  const B=new Builder();
  for(let x=6;x<=27;x++){const zc=58+(27-x)*.25;
    for(let z=Math.round(zc-4);z<=Math.round(zc+4);z++)for(let y=-4;y<=4;y++)stoneVox(B,x,y,z);
    B.fill(x,5,Math.round(zc-3),x,5,Math.round(zc+3),'#8d8578');}
  B.fill(8,5,58,14,7,64,'#6d665c');
  B.cylinder(11,61,7,12,2.2,'#c9c2b2',1);B.cylinder(11,61,12,13,2.6,'#4b4740',0,false);
  G.add(11,13.6,61,2.2,2.4,2.2,base('#ffcf8f'));
  B.rod(new THREE.Vector3(18,5,60),new THREE.Vector3(18,15,60),.7,'#6c5539');
  for(let y=6;y<=14;y+=2)B.rod(new THREE.Vector3(18,y,58.6),new THREE.Vector3(18,y+1,61.4),.25,'#8a7a5c');
  B.fill(18.2,11,59.6,20,12.4,60.4,'#c0392b');      // signal board
  scene.add(B.mesh(matCity,true,true));
  addGlow(11,13.6,61,20,0xffd79a,.9);
}
function buildIslet(){
  const B=new Builder(),X=-27,Z=40;
  for(let dx=-9;dx<=9;dx++)for(let dz=-9;dz<=9;dz++){
    const d=Math.hypot(dx,dz)/9;if(d>1)continue;
    const top=Math.round(6*(1-d*d*.8)+h2(dx*3,dz*5)*2);
    for(let y=-3;y<=top;y++)stoneVox(B,X+dx,y,Z+dz);
  }
  B.cylinder(X,Z,6,18,3.4,'#a89e8c',1.4);
  B.cylinder(X,Z,18,19,4.4,'#6f6759',0,false);
  for(let a=0;a<12;a++){const t=a/12*Math.PI*2;B.add(X+Math.cos(a)*4,20.2,Z+Math.sin(a)*4,1,1,1,'#5f584c');}
  B.cylinder(X,Z,14,17,3.6,'#8b8170',0,false);
  G.add(X-3.6,12,Z,1.4,1.6,1.2,base('#ffc98a'));G.add(X,16,Z+3.4,1.4,1.6,1.2,base('#ffc98a'));
  // two guns
  for(const s of[-1,1]){B.slab(X+s*2.4,20.6,Z+s*2,1.6,.8,1.6,'#3f4448');
    B.rod(new THREE.Vector3(X+s*2.4,21,Z+s*2),new THREE.Vector3(X+s*2.4,21.4,Z+s*(2+3)),.55,'#333a3e');}
  scene.add(B.mesh(matCity,true,true));
  flags.push({x:X,y:22,z:Z,w:6,h:3.4,col:0x2f6ea5,anchor:[X+21,0,Z]});
}

/* ===================================================================
   9 · town
=================================================================== */
function roofSteps(B,x0,x1,za,zd,yTop,hex){
  const cz=(za+zd)/2;
  for(let z=za-1;z<=zd+1;z++){
    const hy=yTop+(Math.abs(z-cz)<=Math.abs(za-1-cz)?Math.round(Math.abs(zd-za)/2)-Math.abs(z-(za+zd)/2):-9);
    if(hy<yTop)continue;
    B.fill(x0-1,hy,z,x1,hy,z,hex);
    if(z===za-1||z===zd+1)B.fill(x0-1,hy,z,x1,hy,z,hex);
  }
}
function gable(B,x,y0,y1,za,zd,hex){
  const cz=(za+zd)/2,half=Math.abs(zd-za)/2;
  for(const xw of[x,y1]){
    for(let z=za;z<=zd;z++){const hy=y0+Math.round(half-Math.abs(z-cz));if(hy<y0)continue;B.fill(xw,y0,z,xw,hy,z,hex);}
  }
}
function house(B,x,z,w,d,h,o={}){
  const x0=Math.round(x-w/2),x1=Math.round(x+w/2),z0=Math.round(z-d/2),z1=Math.round(z+d/2);
  const y=o.y,wall=o.wall||'#e6dbc2',roof=o.roof||'#8d4535';
  B.fill(x0,y,z0,x1,y+h,z1,wall);
  // plinth
  B.fill(x0,y,z0,x1,y,z1,'#736b5d');
  // roof (ridge along x)
  const half=Math.round(d/2);
  for(let i=0;i<=half;i++){const yy=y+h+1+i;B.fill(x0-1,yy,z0+i,x1+1,yy,z0+i,roof);B.fill(x0-1,yy,z1-i,x1+1,yy,z1-i,roof);}
  B.fill(x0-1,y+h+1+half,z0+half,x1+1,y+h+1+half,z0+half,'#9d5040');
  for(const zz of[z0,z1])for(let i=0;i<=half;i++)B.fill(x0-1,y+h+1+i-(half-Math.abs(zz-((z0+z1)/2))),zz,x1+1,y+h+1+i,zz,roof);
  // windows on the sea (-x) face + town (+x) face
  const lit=o.lit!==false;
  for(const fx of[x0,x1])for(let k=0;k<Math.max(1,Math.floor(w/4));k++){
    const wz=z0+2+k*Math.max(3,(d-3)/Math.max(1,Math.floor(w/4)));
    if(wz>z1-1)continue;
    for(let wy=y+2;wy<=y+Math.min(h-1,5);wy+=3){
      B.fill(fx,wy,wz,fx,wy+1,wz+1,'#3b4650');
      if(lit&&h3(fx,wy,wz)>.32)G.add(fx===x0?fx-.1:fx+.1,wy+.5,wz+.5,.9,1.3,.9,base(o.win||'#ffcf8e'));
    }
  }
  // door
  B.fill(x0,y,z0+Math.round(d/2)-1,x0,y+2,z0+Math.round(d/2)+1,'#4a3b2c');
  if(o.chimney){
    const cx=o.chimneySide?x1-1:x0+1;
    B.fill(cx,y+h,z1-2,cx,y+h+4,z1-1,'#8f6f5c');
    smokePts.push([cx+.5,y+h+4.6,z1-1.5]);
  }
  return{x,z,w,d,y};
}
function tower(B,cx,cz,y,r,h,hex,flagCol){
  B.cylinder(cx,cz,y,y+h,r,hex,0,false);
  for(let a=0;a<12;a++){const t=a/12*Math.PI*2;B.add(cx+Math.cos(a)*(r+.6),y+h+1,cz+Math.sin(a)*(r+.6),1.1,1.2,1.1,'#6a6255');}
  B.cylinder(cx,cz,y+h+2,y+h+6,r-.6,hex,0,false);
  G.add(cx-r+1,y+h+4,cz,1.2,1.6,1.2,base('#ffcf8e'));
  B.rod(new THREE.Vector3(cx,y+h+6,cz),new THREE.Vector3(cx,y+h+13,cz),.4,'#5c564c');
  if(flagCol)flags.push({x:cx+3,y:y+h+11.4,z:cz,w:5.6,h:3,col:flagCol});
}
let windmillBlades=null;
function buildTown(){
  const B=new Builder(),E=new Builder();G=E;
  const QY=QUAY_Y;
  // waterfront row
  house(B,35,-50,10,10,6,{y:QY,wall:'#efe6d2',roof:'#7d3b3b',chimney:true});
  house(B,33,-38,8,7,5,{y:QY,wall:'#e3d3b6',roof:'#8b4a34',chimney:true});
  house(B,33,-29,7,6,4,{y:QY,wall:'#dcd6c3',roof:'#6d5a4a'});
  house(B,35,-6,10,9,6,{y:QY,wall:'#e9dcc0',roof:'#96513a',chimney:true,win:'#ffd79a'});
  house(B,33,3,7,6,5,{y:QY,wall:'#dfd3ba',roof:'#7c4a3a'});
  house(B,33,44,8,9,5,{y:QY,wall:'#e7dcc4',roof:'#8b5a3c',chimney:true});
  house(B,34,54,9,8,4,{y:QY,wall:'#d9cdb2',roof:'#6f4f3c'});
  // warehouse block
  const W=B;
  W.fill(30,7,14,42,14,32,'#b8837a');W.fill(29,14,13,43,15,33,'#5f4a3f');
  for(let z=16;z<=30;z+=4){W.fill(29.6,9,z,29.6,12,z,'#4a3b34');G.add(29.5,10.5,z+.5,1.2,1.8,1,base('#ffc37e'));}
  W.fill(30,15,22,42,17,24,'#a3746b');W.fill(29,17,21,43,18,25,'#544039');
  // crane on the quay
  for(const s of[-1,1]){W.fill(28.5,7,20+s*3,30.5,20,21+s*3,'#6f5537');}
  W.rod(new THREE.Vector3(29.5,19,20),new THREE.Vector3(21,23,20),1.2,'#7a5c3c');
  W.rod(new THREE.Vector3(29.5,19,20),new THREE.Vector3(34,22,20),.9,'#7a5c3c');
  W.rod(new THREE.Vector3(29.5,14,20),new THREE.Vector3(29.5,20,16.6),.35,'#8a7a5c');
  W.rod(new THREE.Vector3(29.5,14,20),new THREE.Vector3(29.5,20,23.4),.35,'#8a7a5c');
  W.fill(29,7,18,31,8.5,22,'#5d4932');
  // market stalls with awnings
  for(let i=0;i<4;i++){
    const z=36+i*5;
    W.fill(30,7,z,33,8.5,z+3,'#7d5c3c');
    for(let k=0;k<=3;k++)W.fill(29,9.6,z+k,34,10,z+k,k%2?'#d8cfbc':'#c25a45');
    W.rod(new THREE.Vector3(29.4,10,z+.3),new THREE.Vector3(29.4,7.2,z-.4),.22,'#6a5136');
    for(let k=0;k<4;k++)W.add(30.4+k*.9,8.9,z+1.5,.8,.6,.8,k%2?'#c76a4a':'#7fa05a');
  }
  // church on the rise
  const chY=terrainH(58,-24);
  house(B,58,-24,10,16,7,{y:chY,wall:'#e9e0cb',roof:'#6a5f52'});
  tower(B,58,-31,chY,3.4,18,'#ded4bd',0xd7503b);
  for(let a=0;a<4;a++){const t=a/4*Math.PI*2;B.add(58+Math.cos(t)*2.4,chY+26,(-31)+Math.sin(t)*2.4,1,1,1,'#c9c2b2');}
  B.rod(new THREE.Vector3(58,chY+26,-31),new THREE.Vector3(58,chY+30,-31),.5,'#7a6a52');
  G.add(58,chY+18,-34.6,2,2.4,1,base('#ffd79a'));
  // citadel on the hill
  const CY=31;
  B.fill(76,CY,-16,96,CY+1,8,'#8c8375');
  B.fill(76,CY,-16,96,CY+8,8,'#9a9082');
  B.fill(75,CY+8,-17,97,CY+9,9,'#7e7566');
  for(let x=76;x<=96;x+=2){B.fill(x,CY+10,-17,x,CY+11,-17,'#7e7566');B.fill(x,CY+10,9,x,CY+11,9,'#7e7566');}
  for(let z=-16;z<=8;z+=2){B.fill(76,CY+10,z,76,CY+11,z,'#7e7566');B.fill(96,CY+10,z,96,CY+11,z,'#7e7566');}
  tower(B,76,8,CY-2,4,16,'#a89e8c',0x2f6ea5);tower(B,96,8,CY-2,4,16,'#a89e8c',0x2f6ea5);
  tower(B,76,-16,CY-2,4,16,'#a89e8c',0xd7503b);tower(B,96,-16,CY-2,4,16,'#a89e8c',0xd7503b);
  B.fill(82,CY,-6,90,CY+13,0,'#a3998a');B.fill(81,CY+13,-7,91,CY+14,1,'#6f665a');
  for(let y=CY+3;y<=CY+11;y+=3){G.add(81.6,y,-3,1.2,1.6,1,base('#ffcf8e'));G.add(81.6,y,-1,1.2,1.6,1,base('#ffcf8e'));}
  flags.push({x:86+3,y:CY+21,z:-3,w:7,h:4.2,col:0xd7503b});
  B.fill(84,CY,-16,88,CY+5,-13,'#5b4c3a');       // gate
  for(let i=0;i<5;i++)G.add(86,31.5,-15.4+i,1.1,1.1,1.1,base('#ffd79a'));
  // beacon brazier
  B.slab(93,CY+9.5,5,2,1.6,2,'#4d463c');addGlow(93,CY+11,5,16,0xffb35c,1);
  smokePts.push([93,CY+11,5]);
  // windmill
  const WY=terrainH(50,32);
  B.cylinder(50,WY,32,42,3.2,'#e0d5bb',1.2,false);
  B.cylinder(50,WY,42,43,3.8,'#6f5a44',0,false);
  const bg=new THREE.Group();bg.position.set(50,WY+43,32.6);
  const MB=new Builder();
  for(const a of[0,1,2,3]){
    const q=new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0,0,1),a*Math.PI/2);
    for(let i=1;i<=9;i++)MB.add(Math.cos(a*Math.PI/2)*i*1.15,Math.sin(a*Math.PI/2)*i*1.15,0,
      1.1,1.1,.45,i>4?'#e6dcc4':'#c9c2b2',q);
  }
  bg.add(MB.mesh(matSail,true,false));scene.add(bg);windmillBlades=bg;
  // hillside terrace houses
  const spots=[[46,-52,7,6,4],[48,-40,8,6,5],[47,-18,7,6,4],[49,-8,8,7,5],[46,16,7,6,4],
    [52,-46,8,7,5],[54,-32,7,6,4],[55,10,8,7,5],[58,20,7,6,4],[60,-44,9,7,5],[63,-30,8,6,4],
    [66,18,8,7,5],[70,-52,9,8,5],[68,-36,7,6,4],[74,26,8,7,5],[72,40,9,7,5],[62,44,8,6,4]];
  for(const [x,z,w,d,h] of spots){
    const y=terrainH(x,z);
    PADS.push({x0:x-Math.ceil(w/2)-1,x1:x+Math.ceil(w/2)+1,z0:z-Math.ceil(d/2)-1,z1:z+Math.ceil(d/2)+1,y});
    house(B,x,z,w,d,h,{y,wall:['#e6dbc2','#dccfb4','#e9e0cd','#d6c9ae'][(Math.abs(x+z))%4],
      roof:['#8d4535','#7a4a3a','#6b5a4c','#96513a'][(Math.abs(x*z))%4],chimney:h2(x,z)>.45});
  }
  // lamps walking up the hill
  for(let i=0;i<7;i++){const x=40+i*6,z=-22+i*3.2;lamp(B,x,terrainH(x,z),z,true);}
  // trees
  const greens=['#3f6b3c','#4f7d43','#5c8a4a','#38603a'];
  let placed=0,guard=0;
  while(placed<54&&guard++<2200){
    const x=30+Math.floor(h2(guard,1.3)*74),z=-84+Math.floor(h2(2.7,guard)*168);
    if(!inRegion(x,z))continue;const hh=terrainH(x,z);if(hh<8)continue;
    if(padAt(x,z)!==null)continue;
    if(Math.abs(x-50)<4&&Math.abs(z-32)<4)continue;
    if(h2(x*3.7,z*1.9)<.16){ // cypress
      for(let y=1;y<=7;y++)B.add(x,hh+y,z,1.6-y*.12,1,1.6-y*.12,'#2f4a34');
      B.add(x,hh+8,z,1,1.2,1,'#39573d');
    }else{
      for(let y=1;y<=3;y++)B.add(x,hh+y,z,.9,1,.9,'#5b4632');
      const g=greens[(Math.abs(x*5+z)*3)%4];
      for(let dx=-2;dx<=2;dx++)for(let dz=-2;dz<=2;dz++)for(let dy=0;dy<3;dy++){
        if(Math.abs(dx)+Math.abs(dz)+dy>3.4)continue;
        if(h2(x+dx*7,z+dz*3+dy)<.18)continue;
        B.add(x+dx,hh+3+dy,z+dz,1.5,1.2,1.5,g);
      }
    }
    placed++;
  }
  const m=B.mesh(matCity,true,true);scene.add(m);
  const gm=G.mesh(glowMat,false,false);if(gm)scene.add(gm);
}

/* ===================================================================
  10 · the ship
=================================================================== */
const flags=[];
function halfBeam(x){
  if(x>9){const t=(x-9)/15;return Math.max(.25,1-t*t*.96);}
  if(x<-15){const t=(-x-15)/9;return Math.max(.5,1-t*t*.42);}
  return 1;
}
function hullWidth(y){return clamp(Math.pow((y+5.6)/10.7,.30),.1,1);}
function squareSail(S,mx,yTop,hSail,wBase,wTop,belly,furl){
  if(furl){for(let z=-wBase;z<=wBase;z++)S.add(mx-.2,yTop-1,z,1.2,1.2,1,'#dfd5bb');return;}
  for(let z=-wBase;z<=wBase;z++){
    const zf=z/wBase;
    for(let k=0;k<hSail;k++){
      const y=yTop-1-k;
      const wRow=lerp(wBase,wTop,k/(hSail-1));
      if(Math.abs(z)>wRow)continue;
      const bulge=belly*(1-zf*zf)*(1-Math.pow(2*k/hSail-1,2.4));
      S.add(mx+.7+bulge,y,z,1.15,1.15,1,k===0?'#efe7d4':(k>hSail-2?'#e2d7bd':'#e9e0c9'));
    }
  }
}
function triSail(S,a,b,c,belly){
  const minx=Math.min(a.x,b.x,c.x),maxx=Math.max(a.x,b.x,c.x);
  const miny=Math.min(a.y,b.y,c.y),maxy=Math.max(a.y,b.y,c.y);
  const v0=new THREE.Vector3().subVectors(c,b),v1=new THREE.Vector3().subVectors(a,b),v2=new THREE.Vector3().subVectors(b,a);
  const den=v0.x*v1.z-v0.z*v1.x;if(Math.abs(den)<1e-6)return;
  for(let x=Math.round(minx);x<=maxx;x++)for(let y=Math.round(miny);y<=maxy;y++){
    const px=x-b.x,pz=-y-b.y+2*(y-b.y);
    const u=(v0.x*(-(y-b.y))-v0.z*(x-b.x))/den;
    const w=(v1.x*(-(y-b.y))-v1.z*(x-b.x))/den;
    if(u<0||w<0||u+w>1)continue;
    const yy=y,zz=-belly*4*Math.max(0,u)*Math.max(0,1-u-w);
    S.add(x+.4,yy,zz,1.3,1.3,1.1,u>.6?'#efe7d4':'#e6dcc2');
  }
}
let shipG,crewOnDeck=[];
function buildShip(){
  const B=new Builder(),S=new Builder(),R=new Builder(),E=new Builder();
  const HULL='#241f1d',COPPER='#78331f',OCHRE='#c79b4a',DECK='#c19a5f',DECK2='#a8814a',TRIM='#e9e0cc',WOOD='#8a6a45';
  for(let x=-23;x<=24;x++){
    const hb=halfBeam(x)*6.5;
    for(let y=-5;y<=4;y++){
      const hw=Math.round(hb*hullWidth(y));
      const col=y<=-2?COPPER:(y<=0?'#6d2b21':(y===4?OCHRE:(y===3?'#332c28':HULL)));
      if(hw<=1){B.fill(x,y,-hw,x,y,hw,col);continue;}
      B.fill(x,y,-hw,x,y,-hw,col);B.fill(x,y,hw,x,y,hw,col);
      if(y===2&&((x+24)%4===0)){B.add(x,y,-hw,'#e7cf95');B.add(x,y,hw,'#e7cf95');}
      if(y===2&&((x+24)%4===2)){B.add(x,y,-hw,'#3a322c');B.add(x,y,hw,'#3a322c');}
    }
    const dhw=Math.round(hb);
    B.fill(x,5,-dhw,x,5,dhw,x%3===0?DECK2:DECK);
    if(dhw>1){B.add(x,6,-dhw,1,1.2,1,'#b98d55');B.add(x,6,dhw,1,1.2,1,'#b98d55');}
  }
  // raised decks
  B.fill(14,6,-5,22,6,5,'#b99156');B.fill(14,7,-4.6,20,7,4.6,'#caa469');
  B.fill(-22,6,-5.6,-13,6,5.6,'#b99156');
  B.fill(-23,6,-5,-21,9,5,TRIM);                 // stern gallery
  for(let z=-4;z<=4;z+=2){B.add(-23.4,7,z,1,2,1.2,base('#2e4a3f'));E.add(-23.6,7,z,.9,1.6,1.1,base('#ffd79a'));}
  B.fill(-22,10,-5,-21,10.6,5,'#c9a45e');
  B.rod(new THREE.Vector3(-23,10.6,0),new THREE.Vector3(-24.5,13.5,0),.5,'#7d5f3f');
  flags.push({x:-24.5,y:12.4,z:0,w:5,h:3,col:0x2f6ea5,parent:true});
  // bowsprit + figurehead
  B.rod(new THREE.Vector3(21,5.5,0),new THREE.Vector3(36,11.5,0),1.3,'#7d5f3f');
  B.rod(new THREE.Vector3(21,6.4,2.6),new THREE.Vector3(31,9.6,1),.6,'#7d5f3f');
  B.rod(new THREE.Vector3(21,6.4,-2.6),new THREE.Vector3(31,9.6,-1),.6,'#7d5f3f');
  B.fill(24,3,-1,25,5.4,1,'#c9a45e');B.add(25.5,4.6,0,.9,1.4,.9,'#e0c98a');
  // anchors
  for(const s of[1,-1]){B.rod(new THREE.Vector3(21,4.4,s*5),new THREE.Vector3(22.4,-1,s*5.6),.32,'#4a4a44');
    B.add(22.6,-1.4,s*5.6,1.6,1,1.6,'#4a4a44');}
  // masts, yards, sails
  const masts=[{x:13,h:33,name:'fore'},{x:-1,h:39,name:'main'},{x:-14,h:28,name:'mizzen'}];
  for(const m of masts){
    for(let y=5;y<=m.h;y++)B.slab(m.x,y,0,1.7,1,1.7,WOOD);
    for(let y=m.h*.62;y<=m.h;y++)B.slab(m.x,y,0,1,1,1,'#96754d');
    const topY=Math.round(m.h*.55);
    B.fill(m.x-1.4,topY,-2.6,m.x+1.4,topY,2.6,'#8d6a42');
    for(const zz of[-2.6,2.6])B.fill(m.x-1.4,topY+1,zz,m.x+1.4,topY+1,zz,'#6f5537');
    for(const yy of[topY,m.h*.8]){B.rod(new THREE.Vector3(m.x,yy,-3.4),new THREE.Vector3(m.x,yy+1.6,0),.3,'#6f5537');
      B.rod(new THREE.Vector3(m.x,yy,3.4),new THREE.Vector3(m.x,yy+1.6,0),.3,'#6f5537');}
    const yards=[{y:m.h*.55,w:9.5,sail:6,furl:false},{y:m.h*.74,w:7.6,sail:5,furl:false},{y:m.h*.88,w:5.2,sail:3.6,furl:true}];
    if(m.name==='main')yards.push({y:m.h*.4,w:11.6,sail:7,furl:true});
    if(m.name==='fore')yards.push({y:m.h*.38,w:10.6,sail:6,furl:true});
    for(const yd of yards){
      B.slab(m.x,yd.y,0,1.1,1.1,yd.w*2,'#7a5c3c');
      B.add(m.x,yd.y-.2,0,1.6,1.4,1.6,'#6a4f34');
      squareSail(S,m.x,yd.y,yd.sail,yd.w,yd.w*.82,1.5,yd.furl);
      for(const s of[1,-1]){R.rod(new THREE.Vector3(m.x,yd.y,s*yd.w),new THREE.Vector3(m.x,yd.y-2.4,s*(yd.w+2.4)),.16,'#6b5c48');}
    }
    // shrouds
    for(const s of[1,-1]){
      for(const dz of[5.2,4.4,3.4]){
        R.rod(new THREE.Vector3(m.x+1.5,5.4,s*dz),new THREE.Vector3(m.x,m.h*.52,s*1.5),.19,'#6f6049');
        R.rod(new THREE.Vector3(m.x-1.5,5.4,s*dz),new THREE.Vector3(m.x,m.h*.52,s*1.5),.19,'#6f6049');
      }
      for(let k=1;k<8;k++){const t=k/8;
        R.rod(new THREE.Vector3(m.x+lerp(1.6,.2,t),lerp(5.4,m.h*.52,t),s*lerp(5.2,1.5,t)),
              new THREE.Vector3(m.x+lerp(1.6,.2,t),lerp(5.4,m.h*.52,t),s*lerp(4.4,1.2,t)),.1,'#8a7a62');}
    }
    // backstays
    R.rod(new THREE.Vector3(m.x,m.h,0),new THREE.Vector3(-21,7,s0(m)*3),.2,'#6b5c48');
  }
  function s0(m){return m.name==='main'?1:m.name==='fore'?2:.5;}
  // forestays + jibs
  R.rod(new THREE.Vector3(13,33,0),new THREE.Vector3(36,11.6,0),.24,'#6b5c48');
  R.rod(new THREE.Vector3(13,25,0),new THREE.Vector3(28,14,0),.2,'#6b5c48');
  triSail(S,{x:35.5,y:11.4},{x:16,y:26},{x:20,y:7.4},1.1);
  triSail(S,{x:27.6,y:14},{x:14,y:24.5},{x:16,y:9},.7);
  // spanker
  for(let y=8;y<=21;y++)for(let x=-22;x<=-14;x++){
    const top=1-(y-8)/13;
    if(x< -14-0+(-8)*top)continue;
    S.add(x+.6,y,-.4,1.2,1.2,1,'#e4dac0');
  }
  // deck furniture
  for(const [hx,hz] of [[8,0],[0,-3],[0,3],[-8,0]])B.fill(hx-1.4,5.4,hz-1.4,hx+1.4,5.6,hz+1.4,'#8d6a42');
  for(let i=0;i<6;i++)B.slab(2+(i%3)*3,6.2,-1+Math.floor(i/3)*2,1.4,1.4,1.4,'#7a583a');
  B.slab(6,6.3,0,2,1.6,2,'#6f5537');
  // crew on deck
  crewOnDeck=[[16,6.6,1.5],[-6,5.6,-2.5],[3,5.6,4.2],[-17,6.6,2]];
  // stern lanterns
  for(const s of[1,-1]){B.slab(-23.4,9.4,s*3.6,1.2,1.6,1.2,'#3e3a33');E.add(-23.9,9.4,s*3.6,1.2,1.2,1.2,base('#ffd9a0'));
    addGlow(-24,9.4,s*3.6,13,0xffcf8e,1);}
  flags.push({x:13+3,y:32.6,z:0,w:4.6,h:2.4,col:0xd7503b,parent:true});

  shipG=new THREE.Group();
  shipG.position.set(-8,0,2);shipG.rotation.y=-.9;
  const mh=B.mesh(matShip,true,true),sm=S.mesh(matSail,true,false),rm=R.mesh(matRope,false,false),em=E.mesh(glowMat,false,false);
  if(mh)shipG.add(mh);if(sm)shipG.add(sm);if(rm)shipG.add(rm);if(em)shipG.add(em);
  scene.add(shipG);

  // anchor cable to the seabed
  const cable=new THREE.Group();const CB=new Builder();
  CB.rod(new THREE.Vector3(10,4,-8),new THREE.Vector3(6,-1,-16),.26,'#7d6c53');
  CB.rod(new THREE.Vector3(6,-1,-16),new THREE.Vector3(2,-2,-24),.26,'#7d6c53');
  for(let i=0;i<9;i++)CB.add(2-i*1.2,-2,-24-i*2.4,1.5,1.2,1.5,'#5c564c');
  const cm=CB.mesh(matRope,false,false);if(cm)cable.add(cm);scene.add(cable);
}
function buildSmallShips(){
  // ketch moored alongside the quay
  const B=new Builder(),S=new Builder();
  const mk=(bx,cx,cz,yaw,len,beam,mh,col,sailed)=>{
    const g=new THREE.Group();g.position.set(cx,0,cz);g.rotation.y=yaw;g.scale.setScalar(bx);
    for(let x=-len/2;x<=len/2;x++){
      const f=Math.max(.3,1-Math.pow((x)/(len/2),2)*.82);
      const hw=Math.round(beam*f);
      for(let y=-3;y<=2;y++){
        const ww=Math.round(hw*hullWidth(y+1.5));
        B.fill(x,y,-ww,x,y,ww,y<=-1?'#6d2b21':'#2c2622');
        if(y===1){B.add(x,y,-ww,'#b98f45');B.add(x,y,ww,'#b98f45');}
      }
      B.fill(x,2.4,-hw,x,2.4,hw,'#b99156');
    }
    B.slab(-len*.18,4,0,1.2,1,1.2,'#7a5c3c');
    for(let y=2;y<=mh;y++)B.slab(len*.08,y,0,1.3,1,1.3,'#8a6a45');
    B.slab(len*.08,mh*.6,0,1,1,beam*1.9,'#7a5c3c');
    if(sailed)squareSail(S,len*.08,mh*.6,mh*.42,beam*1.5,beam*1.2,.9,false);
    else for(let z=-beam*1.3;z<=beam*1.3;z++)S.add(len*.08,mh*.6-1,z,1.1,1.1,1,'#dfd5bb');
    B.rod(new THREE.Vector3(len*.08,mh,0),new THREE.Vector3(-len*.4,3.5,0),.2,'#6b5c48');
    for(const s of[1,-1])B.rod(new THREE.Vector3(len*.08,mh*.7,s*beam),new THREE.Vector3(len*.08,2.6,s*beam*1.2),.2,'#6b5c48');
    for(let i=0;i<3;i++)B.slab(-len*.2+i*2,3,i%2?1.6:-1.6,1.6,1.4,1.6,'#7a583a');
    const m1=B.mesh(matShip,true,true),m2=S.mesh(matSail,true,false);
    g.add(m1);if(m2)g.add(m2);scene.add(g);
    smallShips.push(g);return g;
  };
  mk(1,21,24,-Math.PI/2,24,4.2,17,false);
  mk(.7,-2,44,-1.1,20,3.8,14,true);
  mk(.55,16,-40,-2.2,18,3.4,11,true);
}
const smallShips=[];
let boatG,boatOars;
function buildBoat(){
  const B=new Builder();
  for(let x=-4;x<=4;x++){
    const hw=Math.round(Math.max(.5,2.2*(1-Math.pow(x/4.6,2))));
    B.fill(x,-1,-hw,x,hw>1?1:0,hw,'#7d5f3f');
    B.fill(x,-.4,-hw,x,-.4,hw,'#9a7a52');
  }
  B.fill(-4,-1,-1,4,0,1,'#a9855a');
  for(const s of[1,-1])B.slab(0,.6,s*1.4,.6,.8,.6,'#5b4632');
  B.slab(3.6,1,0,.8,1.4,.8,'#4f3d2b');
  const g=new THREE.Group();
  const m=B.mesh(matShip,true,true);g.add(m);
  const OB=new Builder();
  for(const s of[1,-1])for(let i=0;i<2;i++){
    OB.add(-1+i*2.2,1.4,s*2.6,.24,.24,3,'#c2a06e',new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1,0,0),s*.5));
  }
  boatOars=OB.mesh(matShip,false,false);g.add(boatOars);
  scene.add(g);boatG=g;
}

/* ===================================================================
  11 · clouds, gulls, people, foam, smoke
=================================================================== */
const cloudGroups=[];
function buildClouds(){
  for(let c=0;c<7;c++){
    const B=new Builder();
    const cx=(h2(c*3.1,7)-.5)*640,cz=(h2(3, c*2.7)-.5)*620,cy=54+h2(c,c)*38;
    const n=16+Math.floor(h2(c*9,4)*22);
    for(let i=0;i<n;i++){
      const px=(h2(i,c*11)-.5)*(26+h2(c,i)*22),pz=(h2(c*7,i)-.5)*(20+h2(i,c*5)*20),py=(h2(i*3,c)-.5)*6;
      const s=5+h2(i,c*13)*8;
      const tone=1.02-.16*(py/10+.5);
      B.add(cx+px,cy+py,cz+pz,s,s*.6,s,GRAY(tone),null,1);
    }
    const g=new THREE.Group();
    const m=B.mesh(new THREE.MeshLambertMaterial(),false,false);
    g.add(m);scene.add(g);cloudGroups.push({g,spd:.5+h2(c,2)*.9});
  }
}
const gulls=[];let gullBody,gullWing;
function buildGulls(){
  gullBody=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),matBird,10);
  gullWing=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),matBird,20);
  for(const m of[gullBody,gullWing]){m.frustumCulled=false;scene.add(m);}
  for(let i=0;i<10;i++)gulls.push({cx:10+h2(i,1)*60-30,cz:-10+h2(2,i)*70-35,r:14+h2(i,3)*26,h:26+h2(4,i)*22,
    sp:.22+h2(5,i)*.3,ph:h2(6,i)*6.28});
}
const walkers=[];let peopleMesh;
function buildPeople(){
  const cols=['#c0473a','#3f6f86','#d9b56f','#5c7a52','#8a5f7a','#c9743f'];
  for(let i=0;i<9;i++){
    const z0=-52+h2(i,7)*104;
    walkers.push({x:29+h2(i,3)*11,z:z0,z2:z0+ (h2(i,9)>.5?14:-14),t:h2(i,11),sp:.12+h2(3,i)*.22,c:cols[i%cols.length]});
  }
  peopleMesh=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),new THREE.MeshLambertMaterial(),walkers.length*4);
  peopleMesh.castShadow=true;peopleMesh.frustumCulled=false;scene.add(peopleMesh);
  const c=new THREE.Color();
  for(let i=0;i<walkers.length;i++)for(let k=0;k<4;k++){
    c.set(k===2?walkers[i].c:(k===3?'#e0b892':'#3b3a44'),THREE.SRGBColorSpace);
    peopleMesh.setColorAt(i*4+k,c);
  }
  if(peopleMesh.instanceColor)peopleMesh.instanceColor.needsUpdate=true;
}
let foamMesh;const foamPts=[];
function buildFoam(){
  const add=(x,z,spread,n,sc)=>{for(let i=0;i<n;i++)foamPts.push({x:x+(h2(i,x)-.5)*spread,z:z+(h2(x,i)-.5)*spread,
    sc:sc*(.6+h2(i*3,x)*.8),ph:h2(z,i)*6.28,boat:false});};
  for(let z=-62;z<=62;z+=3)add(23.6,z,1.4,2,.9);
  for(let x=-4;x<=27;x+=3)add(x,-66,2,2,.95);
  for(let x=6;x<=27;x+=3)add(x,64,2,2,.9);
  add(-27,40,11,26,1);add(-27,31,6,10,1);
  for(const s of[-1,1]){for(let i=0;i<12;i++)foamPts.push({x:-8+i*2.4-14,z:2-i*1.6-10,sc:1.1,ph:i*.6,ship:true,k:i});}
  for(let i=0;i<10;i++)foamPts.push({x:0,z:0,sc:.85,ph:i*.63,boat:true,k:i});
  foamMesh=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),matFoam,foamPts.length);
  foamMesh.frustumCulled=false;scene.add(foamMesh);
}
let smokeMesh;const puffs=[];
function buildSmoke(){
  const N=Math.min(70,smokePts.length*10);
  smokeMesh=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),matSmoke,N);
  smokeMesh.frustumCulled=false;scene.add(smokeMesh);
  for(let i=0;i<N;i++){const p=smokePts[i%smokePts.length];
    puffs.push({x:p[0],y:p[1],z:p[2],life:(i/smokePts.length)*4,sp:.6+h2(i,1)*.5,seed:h2(i,2)});}
}
function addGlow(x,y,z,size,color,f=1){
  if(!glowTex){
    const cn=document.createElement('canvas');cn.width=cn.height=128;
    const cx2=cn.getContext('2d');const g=cx2.createRadialGradient(64,64,0,64,64,64);
    g.addColorStop(0,'rgba(255,240,210,1)');g.addColorStop(.25,'rgba(255,205,140,.55)');
    g.addColorStop(.6,'rgba(255,170,90,.14)');g.addColorStop(1,'rgba(255,150,60,0)');
    cx2.fillStyle=g;cx2.fillRect(0,0,128,128);
    glowTex=new THREE.CanvasTexture(cn);glowTex.colorSpace=THREE.SRGBColorSpace;
  }
  const s=new THREE.Sprite(new THREE.SpriteMaterial({map:glowTex,blending:THREE.AdditiveBlending,
    depthWrite:false,transparent:true,opacity:0,fog:false,color}));
  s.position.set(x,y,z);s.scale.setScalar(size);s.userData.f=f;scene.add(s);glowSprites.push(s);
}
let glowTex=null;

/* ===================================================================
  12 · flags (animated instanced cloth)
=================================================================== */
let flagMesh;const flagCells=[];
function buildFlags(){
  for(const f of flags){f.cells=[];
    for(let i=0;i<f.w;i++)for(let j=0;j<f.h;j++)f.cells.push([i,j]);
  }
  let total=0;for(const f of flags)total+=f.cells.length;
  flagMesh=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),new THREE.MeshLambertMaterial({side:THREE.DoubleSide}),total);
  flagMesh.frustumCulled=false;scene.add(flagMesh);
  const c=new THREE.Color();
  let k=0;
  for(const f of flags){f.start=k;
    for(const [i,j] of f.cells){
      c.set(((i+j)%4===0)?f.col:f.col,THREE.SRGBColorSpace).multiplyScalar(.85+.3*h2(i,j));
      flagMesh.setColorAt(k,c);k++;
    }
  }
  if(flagMesh.instanceColor)flagMesh.instanceColor.needsUpdate=true;
}

/* ===================================================================
  13 · staged construction
=================================================================== */
const STEPS=[
  ['laying the soundings',()=>{buildOcean();}],
  ['raising the farlands',()=>{buildFarLands();}],
  ['siting the town terraces',()=>{USE_PADS=true;}],
  ['carving the shoreline',()=>{buildTerrain();}],
  ['building the mole and quay',()=>{buildQuayWall();buildMole();}],
  ['setting the lighthouse',()=>{buildLighthouse();buildSouthPier();buildIslet();}],
  ['raising the houses',()=>{buildTown();}],
  ['caulking the Meridian',()=>{buildShip();buildSmallShips();buildBoat();}],
  ['dressing the rigging',()=>{buildFlags();}],
  ['fitting out the waterfront',()=>{buildFurniture();}],
  ['calling the gulls',()=>{buildClouds();buildGulls();buildPeople();buildFoam();buildSmoke();}],
  ['trimming the light',()=>{tickPreset(1);}]
];
let si=0;
function runStep(){
  const bar=document.getElementById('bar'),stp=document.getElementById('step');
  if(si<STEPS.length){
    stp.textContent=STEPS[si][1]?STEPS[si][0]+'…':'';
    try{STEPS[si][1]();}catch(err){console.error(err);}
    si++;bar.style.width=(si/STEPS.length*100).toFixed(0)+'%';
    requestAnimationFrame(runStep);
  }else{
    document.getElementById('veil').classList.add('gone');
    setTimeout(()=>document.getElementById('veil').style.display='none',1000);
    seedUI();
  }
}
requestAnimationFrame(runStep);

/* ===================================================================
  14 · animation
=================================================================== */
const clock=new THREE.Clock();let t=0;
const tmpM=new THREE.Matrix4(),tmpP=new THREE.Vector3(),tmpQ=new THREE.Quaternion(),tmpS=new THREE.Vector3();
const tmpCol=new THREE.Color();
function animate(){
  requestAnimationFrame(animate);
  const dt=Math.min(clock.getDelta(),.05);t+=dt;
  tickPreset(dt);updateCam(dt);
  waterU.uTime.value=t;skyU.uTime.value=t;
  swellU.value=swellOn?1:0;

  if(beamG)beamG.rotation.y=t*.42;
  if(windmillBlades)windmillBlades.rotation.z=-t*.55;

  // main ship — hull heave, roll, pitch
  if(shipG){
    shipG.position.y=Math.sin(t*.55)*.42+Math.sin(t*1.3)*.12;
    shipG.rotation.z=Math.sin(t*.42)*.035;
    shipG.rotation.x=Math.sin(t*.33)*.022;
    shipG.rotation.y=-.9+Math.sin(t*.17)*.012;
  }
  smallShips.forEach((g,i)=>{g.position.y=Math.sin(t*.7+i)*.3;g.rotation.z=Math.sin(t*.6+i*1.7)*.05;});

  // flags
  if(flagMesh){
    let k=0;
    for(const f of flags){
      for(const [i,j] of f.cells){
        const u=i/f.w;
        const wave=Math.sin(t*7-i*.75+f.start*.1)*(.34*u);
        tmpP.set(f.x+f.anchor?.2:0 + f.x*0,0,0); // placeholder
        const px=f.x+i-1, py=f.y-j+wave*.5, pz=wave;
        tmpP.set(px,py,pz);
        tmpQ.setFromAxisAngle(YAXIS,Math.sin(t*7-i*.75)*.14);
        tmpS.set(1,1,.28);
        if(f.parent){ // flag lives in ship space
          const local=new THREE.Vector3(px,py,pz);
          shipG.localToWorld(local);
          tmpP.copy(local);
        }
        tmpM.compose(tmpP,tmpQ,tmpS);flagMesh.setMatrixAt(k++,tmpM);
      }
    }
    flagMesh.instanceMatrix.needsUpdate=true;
  }

  // clouds drift with the wind
  for(const c of cloudGroups){c.g.position.x+=dt*c.spd;if(c.g.position.x>340)c.g.position.x-=680;}

  // gulls
  if(gullBody){
    for(let i=0;i<gulls.length;i++){
      const g=gulls[i],a=t*g.sp+g.ph;
      const x=g.cx+Math.cos(a)*g.r,z=g.cz+Math.sin(a)*g.r*.7,y=g.h+Math.sin(t*.9+g.ph)*2.2;
      const yaw=-a+Math.PI/2;
      tmpQ.setFromAxisAngle(YAXIS,yaw);
      tmpM.compose(tmpP.set(x,y,z),tmpQ,tmpS.set(2.6,.9,.9));gullBody.setMatrixAt(i,tmpM);
      const flap=Math.sin(t*6.5+g.ph)*.75;
      for(const s of[1,-1]){
        const off=s*2.0;
        const wy=y+flap*1.6;
        const q=new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1,0,0).applyQuaternion(tmpQ),s*flap*.5);
        const m2=new THREE.Matrix4().compose(new THREE.Vector3(x+Math.sin(yaw)*off,y+flap*1.5,z+Math.cos(yaw)*off),q,new THREE.Vector3(2.2,.3,1.1));
        gullWing.setMatrixAt(i*2+(s>0?1:0),m2);
      }
    }
    gullBody.instanceMatrix.needsUpdate=true;gullWing.instanceMatrix.needsUpdate=true;
  }

  // quayside walkers
  if(peopleMesh){
    for(let i=0;i<walkers.length;i++){
      const w=walkers[i];w.t+=dt*w.sp;
      if(w.t>1)w.t-=1;
      const s=w.t<.5?w.t*2:(1-w.t)*2;
      const x=w.x+Math.sin(t*.6+i)*.3,z=lerp(w.z,w.z2,s);
      const face=(w.t<.5)?0:Math.PI;
      const bob=Math.abs(Math.sin(t*6+i))*.28;
      tmpQ.setFromAxisAngle(YAXIS,face);
      const parts=[[0,.9+bob,0,1.1,1.8,1.1],[0,2.4+bob,0,.9,1.1,.9],[-.42,2.95+bob,0,.95,.95,.95]];
      let k=i*4;
      for(const p of parts){tmpM.compose(tmpP.set(x+p[0],QUAY_Y+p[1],z+p[2]),tmpQ,tmpS.set(p[3],p[4],p[5]));peopleMesh.setMatrixAt(k++,tmpM);}
      tmpM.compose(tmpP.set(x,QUAY_Y+.4,z),tmpQ,tmpS.set(1.2,.9,1.2));peopleMesh.setMatrixAt(k++,tmpM);
    }
    peopleMesh.instanceMatrix.needsUpdate=true;
  }

  // pilot boat: quay -> ship -> quay
  if(boatG){
    const cyc=(t*.045)%1, u=cyc<.5?cyc*2:(1-cyc)*2;
    const e=u*u*(3-2*u);
    const A=[24,-22],Bp=[4,8];
    const x=lerp(A[0],Bp[0],e),z=lerp(A[1],Bp[1],e);
    const dx=(Bp[0]-A[0])*(e<.5?1:-1),dz=(Bp[1]-A[1])*(e<.5?1:-1);
    boatG.position.set(x,Math.sin(t*1.1)*.28+ .2,z);
    boatG.rotation.y=Math.atan2(dx,dz)*1.0+Math.PI/2;
    boatG.rotation.z=Math.sin(t*.9)*.06;
    const rowT=Math.sin(t*3.4);
    boatOars.rotation.x=rowT*.45;
    boatOars.position.y=rowT*.2;
  }

  // foam
  if(foamMesh){
    for(let i=0;i<foamPts.length;i++){
      const f=foamPts[i];let x=f.x,z=f.z,y=.55;
      if(f.ship&&shipG){const local=new THREE.Vector3(-16+f.k*2.6,.4,-14+f.k*1.4);
        shipG.localToWorld(local);x=local.x;z=local.z;y=shipG.position.y+.6;}
      if(f.boat&&boatG){const a=i/10*Math.PI*2;
        x=boatG.position.x+Math.cos(a)*2.6;z=boatG.position.z+Math.sin(a)*2.6;y=.5;}
      const sc=f.sc*(.6+.4*Math.sin(t*2.2+f.ph));
      tmpM.compose(tmpP.set(x,y+Math.sin(t*1.3+f.ph)*.22,z),_q.identity(),tmpS.set(sc*1.6,.35,sc*1.6));
      foamMesh.setMatrixAt(i,tmpM);
    }
    foamMesh.instanceMatrix.needsUpdate=true;
  }

  // smoke
  if(smokeMesh){
    for(let i=0;i<puffs.length;i++){
      const p=puffs[i];p.life+=dt*p.sp;
      if(p.life>4)p.life-=4;
      const u=p.life/4;
      const y=p.y+u*9, x=p.x+u*u*4+Math.sin(t*.7+p.seed*9)*u*1.6, z=p.z+Math.sin(p.seed*17)*u*2;
      const s=.7+u*3.1;
      tmpM.compose(tmpP.set(x,y,z),_q.identity(),tmpS.set(s,s,s));smokeMesh.setMatrixAt(i,tmpM);
      tmpCol.copy(scene.fog.color).lerp(new THREE.Color(0x2b2b2b),1-u*1.05).multiplyScalar(1.2);
      smokeMesh.setColorAt(i,tmpCol);
    }
    smokeMesh.instanceMatrix.needsUpdate=true;
    if(smokeMesh.instanceColor)smokeMesh.instanceColor.needsUpdate=true;
    matSmoke.opacity=.30+.14*(1-cur.lamp);
  }

  // glow flicker
  for(let i=0;i<glowSprites.length;i++){
    const s=glowSprites[i];
    s.material.opacity=clamp(cur.lamp*1.05*(.86+.2*Math.sin(t*(2.2+i*.31)+i)),0,1.2)*(s.userData.f??1);
  }
  document.getElementById('rose').style.transform=`rotate(${(cam.th*180/Math.PI).toFixed(1)}deg)`;
  updatePins();
  renderer.render(scene,camera);
}
animate();

addEventListener('resize',()=>{
  camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();
  renderer.setSize(innerWidth,innerHeight);
});

/* ===================================================================
  15 · pins, chips, harbor log
=================================================================== */
const PINS=[
  {p:[-3,36,-60],label:'Mole light',view:'mole',note:' granite tower, 34 m, one flash every ten seconds — the first thing the Meridian picked up at eleven fathoms.'},
  {p:[-8,41,2],label:'Meridian · main top',view:'quarter',note:'Three masts, courses furled. She comes in with the flood and will berth at the custom house before dark.'},
  {p:[86,53,-3],label:'Citadel of St Anselm',view:'chart',note:'Four bastions above the town. The signal gun answers every ship that passes the mole head.'},
  {p:[27,22,20],label:'The old crane',view:'quay',note:'Hand-crewed, one ton a lift. Casks of tallow and bales of hemp are already swinging out over the water.'},
  {p:[31,12,44],label:'Fish market',view:'quay',note:'Striped awnings, salt cod on the racks, and the chandlery open till the last sail is furled.'},
  {p:[-27,22,40],label:'The gun islet',view:'approach',note:'Two guns and a lantern. No vessel enters Porto Vela without a board from here.'}
];
const pinsEl=document.getElementById('pins');
PINS.forEach((d,i)=>{
  const el=document.createElement('div');el.className='pin';
  el.innerHTML=`<span class="ring"></span><b class="tag">${d.label}</b>`;
  el.onclick=()=>{setView(d.view);
    document.querySelector('#plate .lede').innerHTML=
      `<b>${d.label}</b> — ${d.note}`;};
  pinsEl.appendChild(el);d.el=el;
});
const V=new THREE.Vector3();
function updatePins(){
  for(const d of PINS){
    if(!showPins){d.el.style.opacity=0;d.el.style.pointerEvents='none';continue;}
    V.set(d.p[0],d.p[1],d.p[2]).project(camera);
    const on=V.z<1&&V.x>-1.05&&V.x<1.05&&V.y>-1.05&&V.y<1.05;
    const dist=camera.position.distanceTo(new THREE.Vector3(d.p[0],d.p[1],d.p[2]));
    d.el.style.opacity=on?clamp(1.5-dist/420,.12,1):0;
    d.el.style.pointerEvents=on?'auto':'none';
    d.el.style.left=((V.x*.5+.5)*innerWidth)+'px';
    d.el.style.top=((-V.y*.5+.5)*innerHeight)+'px';
  }
}
const VIEWS={
  approach:{r:214,th:-.86,ph:1.12,t:[22,13,4],label:'Approach'},
  quarter:{r:104,th:-1.32,ph:1.2,t:[-6,17,2],label:'Quarterboard'},
  mole:{r:96,th:-1.62,ph:1.33,t:[-4,9,-52],label:'The mole'},
  quay:{r:88,th:-.24,ph:1.4,t:[34,11,18],label:'Waterfront'},
  mast:{r:52,th:-1.05,ph:.86,t:[-6,30,1],label:'Crow\u2019s nest'},
  chart:{r:300,th:-.55,ph:.2,t:[20,0,-2],label:'Chart view'}
};
function setView(k){const v=VIEWS[k];want.r=v.r;want.th=v.th;want.ph=v.ph;
  want.tx=v.t[0];want.ty=v.t[1];want.tz=v.t[2];
  document.getElementById('viewName').textContent=v.label;
  [...document.querySelectorAll('#views .chip')].forEach(c=>c.classList.toggle('on',c.dataset.v===k));}
const LIGHTS={golden:'Golden',blue:'Blue hour',night:'Night'};
function seedUI(){
  const vc=document.getElementById('views');
  Object.entries(VIEWS).forEach(([k,v])=>{
    const b=document.createElement('button');b.className='chip'+(k==='approach'?' on':'');b.dataset.v=k;
    b.textContent=v.label;
    b.onmouseenter=()=>document.getElementById('viewName').textContent=v.label;
    b.onclick=()=>setView(k);vc.appendChild(b);
  });
  const lc=document.getElementById('lights');
  Object.entries(LIGHTS).forEach(([k,v])=>{
    const b=document.createElement('button');b.className='chip'+(k==='golden'?' on':'');
    b.textContent=v;
    b.onmouseenter=()=>document.getElementById('lightName').textContent=v;
    b.onclick=()=>{preset=k;document.getElementById('lightName').textContent=v;
      [...lc.children].forEach(c=>c.classList.remove('on'));b.classList.add('on');};
    lc.appendChild(b);
  });
  document.querySelectorAll('.toggle').forEach(el=>{
    el.onclick=()=>{el.classList.toggle('on');const on=el.classList.contains('on');
      if(el.dataset.t==='orbit')autoOrbit=on;
      if(el.dataset.t==='pins'){showPins=on;}
      if(el.dataset.t==='swell')swellOn=on;};
  });
  pushLog('pilot off the bar, bearing in on the flood');
}
const LOGS=[
  'main course down — she answers the wheel',
  'shoal 4 fathoms, sand bank east of the mole',
  'crane made fast, taking in tallow and hemp',
  'signal gun from the citadel, two flashes',
  'lamps lit along the quay, wind NNW 11',
  'water cask cart at the custom house steps',
  'gulls over the mole head — squid in the shallows',
  'topgallants furl, lay aft to make ship tidy'
];
let logIdx=0;
function pushLog(msg){
  const box=document.getElementById('log');
  const mins=Math.floor(17*60+24+t*1.4);
  const hh=String(Math.floor(mins/60)%24).padStart(2,'0'),mm=String(mins%60).padStart(2,'0');
  const d=document.createElement('div');d.className='logline';
  d.innerHTML=`<span class="t">${hh}:${mm}</span>${msg}`;
  box.prepend(d);while(box.children.length>4)box.lastChild.remove();
}
setInterval(()=>{
  const mins=Math.floor(17*60+24+t*1.4);
  document.getElementById('clock').textContent=String(Math.floor(mins/60)%24).padStart(2,'0')+':'+String(mins%60).padStart(2,'0');
  document.getElementById('wind').textContent='NNW '+(9+Math.round(3*Math.abs(Math.sin(t*.21))))+' kn';
  document.getElementById('swell').textContent=(swellOn?(0.6+0.5*Math.abs(Math.sin(t*.13))).toFixed(1):'0.0')+' m';
  document.getElementById('tide').textContent='flood +'+(1.0+0.5*Math.sin(t*.07)).toFixed(1)+' m';
  pushLog(LOGS[logIdx++%LOGS.length]);
},4200);
</script>
</body>
</html>
```

A few things worth poking at:

- **The sea is a shader, not an animation loop** — each instanced cube displaces itself in the vertex stage and recomputes its own normal, so the sun glitter path crawls across the whole bay for free, and the "Sea swell" toggle just zeroes the amplitude.
- **Mixed voxel scales**: 1-unit voxels for the harbor, ship and town; 4-unit blocks for the far mountain silhouettes and 8-unit blocks for the outer ocean — a deliberate LOD that keeps the horizon readable while staying blocky.
- **Click a chart pin** and the camera flies there while the title block rewrites itself with that spot's note. The compass rose in the corner tracks your orbit.
- Night is the version to see at — the beam, the stern lanterns, and every window on the hillside come up on their own ramp.