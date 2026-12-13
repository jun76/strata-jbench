# Calling at the Harbour

Everything below is one file — procedural voxels, no assets. Three.js is the only dependency (loaded as an ES module).

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1" />
<title>Calling at the Harbour — a voxel diorama</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,400;0,9..144,700;0,9..144,900;1,9..144,400;1,9..144,600&family=IBM+Plex+Mono:wght@300;400;600&display=swap" rel="stylesheet">
<style>
  :root{
    --ink:#06121d; --ink2:#0a2233;
    --brass:#e3b45f; --brassDim:#9c7838;
    --foam:#eaf5f8; --mist:#9cb6c8;
    --red:#d15a4b; --green:#66b291;
  }
  *{box-sizing:border-box}
  html,body{height:100%;margin:0;overflow:hidden;background:var(--ink)}
  body{font:300 12px/1.6 "IBM Plex Mono",ui-monospace,monospace;color:var(--foam);letter-spacing:.03em;
       -webkit-font-smoothing:antialiased}
  #view{position:fixed;inset:0;display:block;touch-action:none}

  /* ---- ambient overlays ---- */
  .fx{position:fixed;inset:0;pointer-events:none}
  #grain{opacity:.055;mix-blend-mode:overlay;
    background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='170' height='170'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='3' stitchTiles='stitch'/></filter><rect width='170' height='170' filter='url(%23n)' opacity='.55'/></svg>")}
  #vig{background:radial-gradient(125% 95% at 52% 42%,rgba(0,0,0,0) 40%,rgba(3,10,17,.6) 100%)}
  #frame{inset:15px;border:1px solid rgba(227,180,95,.16)}
  #frame span{position:absolute;width:11px;height:11px;border:1px solid rgba(227,180,95,.5)}
  #frame span:nth-child(1){left:-1px;top:-1px;border-right:0;border-bottom:0}
  #frame span:nth-child(2){right:-1px;top:-1px;border-left:0;border-bottom:0}
  #frame span:nth-child(3){left:-1px;bottom:-1px;border-right:0;border-top:0}
  #frame span:nth-child(4){right:-1px;bottom:-1px;border-left:0;border-top:0}

  /* ---- plates ---- */
  .panel{position:fixed;pointer-events:none;border-radius:3px;
    background:linear-gradient(180deg,rgba(9,27,43,.80),rgba(5,14,23,.90));
    border:1px solid rgba(227,180,95,.24);
    box-shadow:0 26px 70px -34px rgba(0,0,0,.9), inset 0 1px 0 rgba(255,255,255,.06);
    transition:border-color .35s ease, opacity .5s ease, transform .5s ease}
  .panel:hover{border-color:rgba(227,180,95,.42)}
  .panel > *{pointer-events:auto}
  .rise{animation:rise .9s cubic-bezier(.2,.7,.2,1) both}
  @keyframes rise{from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:none}}

  .kicker{font-size:9.5px;letter-spacing:.3em;text-transform:uppercase;color:var(--brass);opacity:.85}
  .rule{height:1px;background:linear-gradient(90deg,rgba(227,180,95,.6),rgba(227,180,95,0))}

  /* masthead */
  #mast{left:34px;top:34px;max-width:min(46vw,560px);padding:0;animation-delay:.15s}
  #mast .kicker{display:flex;gap:14px;align-items:center}
  #mast .kicker em{font-style:normal;color:var(--mist);letter-spacing:.22em;opacity:.7}
  h1{margin:.45em 0 0;font-family:Fraunces,Georgia,serif;font-weight:400;font-style:italic;
     font-size:clamp(27px,4.9vw,64px);line-height:.9;letter-spacing:-.015em;color:#f2fbfd;
     text-shadow:0 8px 30px rgba(0,0,0,.6)}
  h1 b{display:block;font-style:normal;font-weight:900;font-size:.5em;letter-spacing:.06em;
       text-transform:uppercase;color:var(--brass);margin-top:.28em;text-shadow:0 6px 22px rgba(0,0,0,.55)}
  #mast p{margin:.9em 0 0;max-width:42ch;color:#cfe0e9;font-size:11.5px;line-height:1.7;opacity:.9}
  #mast p strong{color:#fff;font-weight:600}

  /* clock plate */
  #clockplate{right:34px;top:34px;padding:14px 18px 16px;min-width:200px;animation-delay:.3s;text-align:right}
  #theHour{font-family:Fraunces,serif;font-weight:700;font-size:42px;line-height:.86;
    font-variant-numeric:tabular-nums;letter-spacing:-.02em;color:#f4fbfd}
  #thePhase{font-size:10px;letter-spacing:.26em;text-transform:uppercase;color:var(--brass);margin-top:6px}
  #tideWrap{margin-top:12px;display:flex;gap:10px;align-items:flex-end;justify-content:flex-end}
  .gauge{width:8px;height:44px;border:1px solid rgba(227,180,95,.35);background:rgba(0,0,0,.35);position:relative;overflow:hidden}
  .gauge i{position:absolute;left:0;right:0;bottom:0;background:linear-gradient(180deg,#8fd3e6,#2c6f8c);transition:height .5s cubic-bezier(.2,.7,.2,1)}
  .meta{font-size:10px;color:var(--mist);letter-spacing:.14em}
  .meta b{display:block;color:#e9f3f7;font-weight:600;font-size:12px;letter-spacing:.06em;font-variant-numeric:tabular-nums}

  /* instruments */
  #instr{right:34px;top:196px;width:232px;padding:13px 15px 15px;animation-delay:.45s}
  #instr h2,.plabel{margin:0 0 10px;font-size:9.5px;letter-spacing:.28em;text-transform:uppercase;color:var(--brass)}
  .row{display:flex;justify-content:space-between;align-items:center;gap:10px;padding:5px 0;
       border-bottom:1px dashed rgba(255,255,255,.07)}
  .row:last-child{border-bottom:0}
  .row label{font-size:9.5px;letter-spacing:.2em;text-transform:uppercase;color:var(--mist)}
  .val{font-weight:600;font-size:12px;color:#eef6f9;font-variant-numeric:tabular-nums;text-align:right}
  .pop{animation:pop .45s ease}
  @keyframes pop{0%{transform:scale(1)}22%{transform:scale(1.16);color:#fff;text-shadow:0 0 14px rgba(227,180,95,.7)}100%{transform:scale(1)}}
  .bar{height:4px;background:rgba(255,255,255,.09);margin-top:7px;overflow:hidden;border-radius:2px}
  .bar i{display:block;height:100%;background:linear-gradient(90deg,var(--brassDim),var(--brass));
         transition:width .5s cubic-bezier(.2,.7,.2,1)}
  #compass{width:64px;height:64px;display:block;margin:2px auto 8px}
  #compass .needle{transition:transform .5s cubic-bezier(.2,.7,.2,1);transform-origin:32px 32px}
  .dot{width:7px;height:7px;border-radius:50%;background:#3d4b57;box-shadow:0 0 0 0 rgba(0,0,0,0)}
  .dot.on{background:var(--brass);animation:led 2.4s ease-in-out infinite}
  .dot.green{background:var(--green)}
  @keyframes led{0%,100%{box-shadow:0 0 0 0 rgba(227,180,95,.0),0 0 6px rgba(227,180,95,.5)}
                 50%{box-shadow:0 0 0 4px rgba(227,180,95,.08),0 0 12px rgba(227,180,95,.8)}}

  /* control plate */
  #plate{left:34px;bottom:34px;width:min(360px,44vw);padding:14px 16px 16px;animation-delay:.6s}
  .ctrl{margin:0 0 13px}
  .ctrl .top{display:flex;justify-content:space-between;align-items:baseline;gap:8px}
  .ctrl .top label{font-size:9.5px;letter-spacing:.26em;text-transform:uppercase;color:var(--mist)}
  .ctrl .top .num{font-family:Fraunces,serif;font-weight:700;font-size:16px;color:var(--brass);font-variant-numeric:tabular-nums}
  input[type=range]{-webkit-appearance:none;appearance:none;width:100%;height:18px;background:transparent;margin:6px 0 0;cursor:ew-resize}
  input[type=range]::-webkit-slider-runnable-track{height:3px;border-radius:2px;
    background:linear-gradient(90deg,rgba(227,180,95,.75),rgba(255,255,255,.12))}
  input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:13px;height:13px;margin-top:-5px;
    background:#f6e3b4;border:1px solid #6b4f1f;transform:rotate(45deg);border-radius:2px;
    box-shadow:0 0 0 0 rgba(227,180,95,.35);transition:box-shadow .25s ease,background .25s ease}
  input[type=range]:hover::-webkit-slider-thumb,input[type=range]:active::-webkit-slider-thumb{
    background:#fff3d2;box-shadow:0 0 0 6px rgba(227,180,95,.18)}
  input[type=range]::-moz-range-track{height:3px;background:rgba(255,255,255,.15)}
  input[type=range]::-moz-range-thumb{width:12px;height:12px;background:#f6e3b4;border:1px solid #6b4f1f;transform:rotate(45deg)}
  .ticks{display:flex;justify-content:space-between;font-size:8.5px;letter-spacing:.16em;color:rgba(156,182,200,.55);margin-top:3px}

  .btns{display:flex;flex-wrap:wrap;gap:7px;margin-top:4px}
  .btn{font:inherit;font-size:10px;letter-spacing:.18em;text-transform:uppercase;color:#dfeaf0;
    padding:8px 12px;border:1px solid rgba(227,180,95,.3);background:rgba(255,255,255,.03);
    clip-path:polygon(0 0,calc(100% - 9px) 0,100% 9px,100% 100%,9px 100%,0 calc(100% - 9px));
    cursor:pointer;display:inline-flex;gap:8px;align-items:center;
    transition:transform .18s cubic-bezier(.2,.8,.2,1),background .25s,border-color .25s,color .25s}
  .btn:hover{transform:translateY(-2px);background:rgba(227,180,95,.12);border-color:rgba(227,180,95,.7);color:#fff8e6}
  .btn:active{transform:translateY(0) scale(.98)}
  .btn.on{background:rgba(227,180,95,.2);border-color:var(--brass);color:#fff4d8}
  .btn i{width:6px;height:6px;background:#4a5964;border-radius:50%;transition:background .25s,box-shadow .25s}
  .btn.on i{background:var(--brass);box-shadow:0 0 8px rgba(227,180,95,.9)}

  /* view chips */
  #views{right:34px;bottom:34px;display:flex;flex-direction:column;align-items:flex-end;gap:8px;animation-delay:.75s}
  .chip{font:inherit;font-size:9.5px;letter-spacing:.22em;text-transform:uppercase;color:#cfe0e9;cursor:pointer;
    padding:7px 13px;border:1px solid rgba(255,255,255,.14);background:rgba(6,17,27,.6);border-radius:2px;
    position:relative;overflow:hidden;transition:color .3s,border-color .3s,transform .2s}
  .chip::before{content:'';position:absolute;left:0;top:0;bottom:0;width:0;background:rgba(227,180,95,.16);transition:width .35s cubic-bezier(.2,.7,.2,1)}
  .chip:hover{color:#fff5df;border-color:rgba(227,180,95,.55);transform:translateX(-3px)}
  .chip:hover::before{width:100%}
  .chip span{position:relative}
  .chip.sel{color:#fff2d4;border-color:var(--brass)}
  .chip.sel::before{width:100%;background:rgba(227,180,95,.22)}
  #hint{position:fixed;right:34px;bottom:8px;font-size:8.5px;letter-spacing:.2em;color:rgba(156,182,200,.5);pointer-events:none}

  /* foot line */
  #foot{left:34px;bottom:8px;font-size:8.5px;letter-spacing:.24em;color:rgba(156,182,200,.45);pointer-events:none}

  body.hud-off .panel,body.hud-off #hint,body.hud-off #foot{opacity:0;transform:translateY(10px)}
  body.hud-off #mast{opacity:.14;transform:none}

  /* boot */
  #boot{position:fixed;inset:0;background:radial-gradient(80% 60% at 50% 50%,#0d2b40,#040d15);
    display:flex;flex-direction:column;justify-content:center;align-items:center;gap:16px;z-index:50;
    transition:opacity .9s ease,visibility .9s}
  #boot.gone{opacity:0;visibility:hidden}
  #boot .bt{font-family:Fraunces,serif;font-style:italic;font-weight:400;font-size:26px;color:#e9f4f8}
  #boot .bk{font-size:9.5px;letter-spacing:.34em;text-transform:uppercase;color:var(--brass)}
  #boot .bbar{width:220px;height:2px;background:rgba(255,255,255,.12);overflow:hidden}
  #boot .bbar i{display:block;height:100%;width:12%;background:var(--brass);animation:sweep 1.3s ease-in-out infinite}
  @keyframes sweep{0%{transform:translateX(-100%)}100%{transform:translateX(760%)}}
  #bootmsg{font-size:10px;color:#ffb0a0;letter-spacing:.14em;min-height:14px}

  @media (max-width:880px){
    #mast{left:20px;top:22px;max-width:70vw}
    #clockplate{right:20px;top:22px;min-width:0;padding:10px 12px}
    #theHour{font-size:30px}
    #instr{display:none}
    #plate{left:20px;bottom:22px;width:calc(100% - 40px)}
    #views{right:20px;bottom:auto;top:120px;flex-direction:row;flex-wrap:wrap;justify-content:flex-end;max-width:60vw}
    #foot,#hint{display:none}
    #frame{inset:8px}
  }
</style>
</head>
<body>
<canvas id="view"></canvas>

<div class="fx" id="grain"></div>
<div class="fx" id="vig"></div>
<div class="fx" id="frame"><span></span><span></span><span></span><span></span></div>

<div id="mast" class="panel rise" style="background:none;border:0;box-shadow:none;padding:0">
  <div class="kicker">Voxel diorama &nbsp;·&nbsp; chart T3 <em>scale 1 cube = 1 m</em></div>
  <h1>Calling at<b>the Harbour</b></h1>
  <p>The barque <strong>Meridian</strong> drops into the sound on a swinging tide: breakwater lit,
     derrick swinging, chimneys smoking, and <strong id="voxCount">—</strong> hand-placed cubes
     of town, sea and canvas. Drag to look around.</p>
</div>

<div id="clockplate" class="panel rise">
  <div class="kicker">Harbour clock</div>
  <div id="theHour">12:48</div>
  <div id="thePhase">Midday</div>
  <div id="tideWrap">
    <div class="meta">Tide<b id="tideVal">+1.4 m</b>sea <span id="seaState">smooth</span></div>
    <div class="gauge"><i id="tideBar" style="height:60%"></i></div>
  </div>
</div>

<aside id="instr" class="panel rise">
  <h2>Ship's instruments</h2>
  <svg id="compass" viewBox="0 0 64 64" aria-hidden="true">
    <circle cx="32" cy="32" r="29" fill="rgba(3,12,20,.55)" stroke="rgba(227,180,95,.3)"/>
    <circle cx="32" cy="32" r="21" fill="none" stroke="rgba(255,255,255,.09)"/>
    <g stroke="rgba(227,180,95,.5)" stroke-width="1">
      <line x1="32" y1="4" x2="32" y2="11"/><line x1="60" y1="32" x2="53" y2="32"/>
      <line x1="4" y1="32" x2="11" y2="32"/><line x1="32" y1="60" x2="32" y2="53"/>
    </g>
    <text x="32" y="18" fill="#e3b45f" font-size="7.5" text-anchor="middle" font-family="IBM Plex Mono">N</text>
    <g class="needle" id="needle">
      <polygon points="32,9 35,32 32,40 29,32" fill="#e3b45f" opacity=".9"/>
      <polygon points="32,55 29,32 32,26 35,32" fill="#7f93a3" opacity=".65"/>
    </g>
    <circle cx="32" cy="32" r="2.4" fill="#0a2233" stroke="#e3b45f"/>
  </svg>
  <div class="row"><label>Bearing</label><span class="val" id="theBearing">312°</span></div>
  <div class="row"><label>Wind</label><span class="val" id="windVal">12 kn</span></div>
  <div class="bar"><i id="windBar" style="width:40%"></i></div>
  <div class="row"><label>Beaufort</label><span class="val" id="beaufort">4 · moderate</span></div>
  <div class="row"><label>Vessel</label><span class="val" id="shipStatus">at anchor</span></div>
  <div class="row"><span class="dot green" id="shipDot"></span><span class="val" id="shipName" style="font-weight:400;color:#bfd3de">Meridian</span></div>
  <div class="row"><span class="dot" id="lampDot"></span><label>Lanterns</label><span class="val" id="lampVal">extinguished</span></div>
  <div class="row"><label>Cubes</label><span class="val" id="voxVal">0</span></div>
  <div class="row"><label>Render</label><span class="val" id="fpsVal">60 fps · full</span></div>
</aside>

<section id="plate" class="panel rise">
  <div class="plabel">Harbour control</div>
  <div class="ctrl">
    <div class="top"><label>Time of day</label><span class="num" id="tlab">12:48</span></div>
    <input id="timeR" type="range" min="0" max="1" step="0.001" value="0.5">
    <div class="ticks"><span>DAWN</span><span>MORN</span><span>NOON</span><span>GOLD</span><span>NIGHT</span></div>
  </div>
  <div class="ctrl">
    <div class="top"><label>Wind</label><span class="num" id="wlab">12 kn</span></div>
    <input id="windR" type="range" min="0" max="1" step="0.001" value="0.42">
    <div class="ticks"><span>CALM</span><span>BRISK</span><span>FRESH</span><span>GALE</span></div>
  </div>
  <div class="btns">
    <button class="btn" id="btnCast"><i></i><span id="castTxt">Cast off</span></button>
    <button class="btn on" id="btnSail"><i></i><span id="sailTxt">Sails set</span></button>
    <button class="btn" id="btnLamp"><i></i><span id="lampTxt">Lanterns auto</span></button>
    <button class="btn" id="btnSquall"><i></i>Squall</button>
    <button class="btn" id="btnUI"><i></i>Instruments</button>
  </div>
</section>

<nav id="views" class="rise" style="pointer-events:none">
  <button class="chip sel" data-v="roadstead"><span>Roadstead</span></button>
  <button class="chip" data-v="quay"><span>Quayside</span></button>
  <button class="chip" data-v="mast"><span>Masthead</span></button>
  <button class="chip" data-v="light"><span>Breakwater</span></button>
  <button class="chip" data-v="headland"><span>Headland</span></button>
</nav>
<div id="hint">drag · scroll · 1–5 · SPACE cast off · H hide</div>
<div id="foot">voxel + three.js · procedurally generated</div>

<div id="boot">
  <div class="bk">Sounding the bay</div>
  <div class="bt">Calling at the Harbour</div>
  <div class="bbar"><i></i></div>
  <div id="bootmsg"></div>
</div>

<script>window.__ok=false;setTimeout(function(){if(!window.__ok){document.getElementById('bootmsg').textContent="Couldn't load three.js — check the network.";document.querySelector('.bbar').style.display='none';}},6000);</script>

<script type="importmap">
{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js"}}
</script>

<script type="module">
import * as THREE from 'three';

/* ============================================================
   utils
   ============================================================ */
const clamp=(v,a,b)=>v<a?a:v>b?b:v;
const lerp=(a,b,t)=>a+(b-a)*t;
function hash2(x,y){const n=Math.sin(x*127.1+y*311.7)*43758.5453;return n-Math.floor(n);}
function hh(x,y,z){const n=Math.sin(x*91.3+y*47.9+z*17.1)*32767.7;return n-Math.floor(n);}

/* ============================================================
   palette
   ============================================================ */
const PAL={
  sea:0x317f9b, seaDeep:0x1b4a63, foam:0xe9f6f9, spray:0xcfe6ee,
  sand:0xd6c39a, wet:0x9d8f73,
  grassA:0x54794a, grassB:0x6a8f55, grassC:0x41643c, heather:0x7a6a52, field:0x86995f,
  rock:0x6f7479, rockD:0x555c63, rockL:0x868b8e,
  stone:0xa89e8d, stoneD:0x837b6e, cobble:0x7c7873, tarmac:0x5f636b,
  brick:0x9a5944, brickD:0x7a4433, white:0xe6e0d0, whiteD:0xc9c3b4,
  slate:0x46515b, tile:0x9a5d46, roofBlue:0x3f4c58,
  wood:0x8a6a45, woodD:0x5c452f, woodL:0xa07c52,
  hull:0x4b3628, tar:0x322924, stripe:0xd7a73f, hullD:0x382a20,
  mast:0xb8894f, mastD:0x8a6338, sail:0xf0e6cf, sailS:0xd6cdb6, band:0x2f6f86,
  rope:0xc3ab80, brass:0xe2b25c, glass:0xffd98a, cool:0xa8d8ff,
  red:0xc8453c, green:0x2f8f6a, iron:0x3a4048, cart:0x7b6242,
  coatA:0x2f4d5e, coatB:0x6b4a3c, coatC:0x35566b, skin:0xd9a97f, hat:0x2b3239
};

/* ============================================================
   renderer / scene / camera
   ============================================================ */
const canvas=document.getElementById('view');
const renderer=new THREE.WebGLRenderer({canvas,antialias:true,powerPreference:'high-performance'});
renderer.setPixelRatio(Math.min(2,window.devicePixelRatio||1));
renderer.setSize(innerWidth,innerHeight);
renderer.outputColorSpace=THREE.SRGBColorSpace;
renderer.toneMapping=THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure=1.12;
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=THREE.PCFSoftShadowMap;
renderer.shadowMap.autoUpdate=false;

const scene=new THREE.Scene();
scene.fog=new THREE.Fog(0xd2e9f1,62,280);

const camera=new THREE.PerspectiveCamera(50,innerWidth/innerHeight,0.6,1600);

const orbit={theta:0.80,phi:1.035,r:84,tx:0,ty:8,tz:-2};
const cur={...orbit};
const VIEWS={
  roadstead:{theta:0.80,phi:1.035,r:84,tx:0,ty:9,tz:-2},
  quay:     {theta:1.02,phi:1.315,r:41,tx:2,ty:6,tz:-13},
  mast:     {theta:0.62,phi:0.86, r:31,tx:0,ty:21,tz:2},
  light:    {theta:1.62,phi:1.26, r:44,tx:-14,ty:9,tz:15},
  headland: {theta:1.34,phi:0.88, r:122,tx:-4,ty:13,tz:-8}
};

/* ============================================================
   lights
   ============================================================ */
const hemi=new THREE.HemisphereLight(0xa9d3e8,0x54665a,0.58);
scene.add(hemi);
const amb=new THREE.AmbientLight(0xffffff,0.10);
scene.add(amb);
const sun=new THREE.DirectionalLight(0xfff3d8,2.35);
sun.castShadow=true;
sun.shadow.mapSize.set(2048,2048);
Object.assign(sun.shadow.camera,{left:-66,right:66,top:66,bottom:-66,near:1,far:420});
sun.shadow.camera.updateProjectionMatrix();
sun.shadow.bias=-0.0007; sun.shadow.normalBias=0.07;
sun.target.position.set(0,6,0);
scene.add(sun,sun.target);

const lamps=[];   // point lights
function lampLight(x,y,z,i=52,dist=30){
  const p=new THREE.PointLight(0xffc978,i,dist,2);
  p.position.set(x,y,z); p.userData.base=i; scene.add(p); lamps.push(p); return p;
}
const beamGroup=new THREE.Group(); scene.add(beamGroup);

/* ============================================================
   voxel collector
   ============================================================ */
const LAYERS=new Map();
function L(n){ if(!LAYERS.has(n)) LAYERS.set(n,[]); return LAYERS.get(n); }
function put(n,x,y,z,hex,sx=1,sy=1,sz=1,j=0){ L(n).push({x,y,z,sx,sy,sz,hex,j}); }
function fill(n,x0,x1,y0,y1,z0,z1,hex,j=0){
  for(let x=x0;x<=x1;x++)for(let y=y0;y<=y1;y++)for(let z=z0;z<=z1;z++) put(n,x,y,z,hex,1,1,1,j);
}
function shell(n,x0,x1,y0,y1,z0,z1,hex,j=0){
  for(let x=x0;x<=x1;x++)for(let y=y0;y<=y1;y++)for(let z=z0;z<=z1;z++){
    const e=(x===x0||x===x1||y===y0||y===y1||z===z0||z===z1);
    if(e) put(n,x,y,z,hex,1,1,1,j);
  }
}
let VOXELS=0;
function build(n,material,cast=true,receive=true,parent=scene,dynamic=false){
  const arr=L(n); if(!arr.length) return null;
  const geo=new THREE.BoxGeometry(1,1,1);
  const m=new THREE.InstancedMesh(geo,material,arr.length);
  if(dynamic) m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  const d=new THREE.Object3D(), col=new THREE.Color();
  for(let i=0;i<arr.length;i++){
    const v=arr[i];
    d.position.set(v.x,v.y,v.z); d.scale.set(v.sx,v.sy,v.sz); d.rotation.set(0,0,0);
    d.updateMatrix(); m.setMatrixAt(i,d.matrix);
    col.setHex(v.hex);
    if(v.j){ const k=1+(hh(v.x,v.y,v.z)-0.5)*v.j*2; col.multiplyScalar(k); }
    m.setColorAt(i,col);
  }
  m.castShadow=cast; m.receiveShadow=receive; m.frustumCulled=false;
  m.instanceMatrix.needsUpdate=true; if(m.instanceColor) m.instanceColor.needsUpdate=true;
  parent.add(m); VOXELS+=arr.length;
  return m;
}

/* ============================================================
   materials
   ============================================================ */
const M={
  world:new THREE.MeshLambertMaterial(),
  ship:new THREE.MeshLambertMaterial(),
  sail:new THREE.MeshLambertMaterial({side:THREE.DoubleSide}),
  water:new THREE.MeshLambertMaterial(),
  sea:new THREE.MeshLambertMaterial(),
  cloud:new THREE.MeshLambertMaterial(),
  warm:new THREE.MeshLambertMaterial({color:0x1c2430,emissive:0xffc266,emissiveIntensity:0}),
  cool:new THREE.MeshLambertMaterial({color:0x18232e,emissive:0x9fd6ff,emissiveIntensity:0}),
  lamp:new THREE.MeshLambertMaterial({color:0x2a2418,emissive:0xffd27a,emissiveIntensity:0}),
  rope:new THREE.LineBasicMaterial({color:0x2b3138,transparent:true,opacity:0.5}),
  rope2:new THREE.LineBasicMaterial({color:0x8d7c58,transparent:true,opacity:0.7}),
  smoke:new THREE.MeshLambertMaterial({transparent:true,opacity:0.42,depthWrite:false}),
  rain:new THREE.MeshBasicMaterial({color:0xbcd6e6,transparent:true,opacity:0.45,depthWrite:false}),
  pool:new THREE.MeshBasicMaterial({color:0xffcd7a,transparent:true,opacity:0,blending:THREE.AdditiveBlending,depthWrite:false}),
  beam:new THREE.MeshBasicMaterial({color:0xffe4a8,transparent:true,opacity:0,blending:THREE.AdditiveBlending,depthWrite:false,side:THREE.DoubleSide}),
  gull:new THREE.MeshLambertMaterial({color:0xf2f6f8}),
  coatA:new THREE.MeshLambertMaterial({color:PAL.coatA}),
  coatB:new THREE.MeshLambertMaterial({color:PAL.coatB}),
  coatC:new THREE.MeshLambertMaterial({color:PAL.coatC}),
  skin:new THREE.MeshLambertMaterial({color:PAL.skin}),
  hat:new THREE.MeshLambertMaterial({color:PAL.hat}),
};

/* ============================================================
   land
   ============================================================ */
const LAND=new Map();
const K=(x,z)=>x+','+z;
const isLand=(x,z)=>LAND.has(K(x,z));
const QX0=-27,QX1=31;

function terrainH(x,z){
  if(z>-6) return 0;
  if(z<-58) return 0;
  if(x>44){                                  // east headland
    const t=Math.min(1,(72-x)/8)*Math.min(1,(z+36)/8)*Math.min(1,(6-z)/10);
    if(t<=0) return 0;
    let h=4+9*Math.exp(-(((x-60)*(x-60))/240+((z+10)*(z+10))/300))+(hash2(x,z)-0.5)*1.2;
    return Math.max(2,Math.round(h*t));
  }
  if(x<-44){                                 // west headland
    const t=Math.min(1,(x+74)/8)*Math.min(1,(z+34)/8)*Math.min(1,(3-z)/10);
    if(t<=0) return 0;
    let h=4+7*Math.exp(-(((x+62)*(x+62))/230+((z+6)*(z+6))/280))+(hash2(x,z)-0.5)*1.1;
    return Math.max(2,Math.round(h*t));
  }
  if(z<=-37){                                // far ridge (背景)
    const t=Math.min(1,(z+58)/5);
    let h=4+12*Math.exp(-((z+48)*(z+48)/110))*(0.6+0.55*Math.abs(Math.sin(x*0.17)))
        +7*Math.exp(-(((x+22)*(x+22))/260))+5*Math.exp(-(((x-24)*(x-24))/200))
        +(hash2(x,z)-0.5)*1.6;
    h*=t;
    if(x>52||x<-56) h*=Math.min(1,(52-x)/8)*1.0;
    if(x<-56) h*=Math.max(0,1);
    return Math.max(0,Math.round(h));
  }
  let d=(-6-z);
  let h=2.2+Math.min(d,17)*0.30;
  h+=9*Math.exp(-(((x+19)*(x+19))/150+((z+27)*(z+27))/240));
  h+=7*Math.exp(-(((x-28)*(x-28))/180+((z+23)*(z+23))/260));
  h+=3.4*Math.exp(-(((x-2)*(x-2))/90+((z+31)*(z+31))/120));
  h+=(hash2(x,z)-0.5)*1.0;
  if(x>=QX0&&x<=QX1&&z>=-11&&z<=-6) h=2;
  if(x>=QX0-2&&x<=QX1+2&&z>=-14&&z<-11) h=3;
  return Math.max(2,Math.round(h));
}
for(let x=-74;x<=72;x++) for(let z=-58;z<=-6;z++){ const h=terrainH(x,z); if(h>0) LAND.set(K(x,z),h); }

function pad(x0,x1,z0,z1,h){ for(let x=x0;x<=x1;x++) for(let z=z0;z<=z1;z++) LAND.set(K(x,z),h); }
function fillDepth(x,z,h){
  let min=h-6;
  const nb=[[1,0],[-1,0],[0,1],[0,-1]];
  let edge=false;
  for(const [dx,dz] of nb){
    if(LAND.has(K(x+dx,z+dz))) min=Math.min(min,LAND.get(K(x+dx,z+dz))-1);
    else edge=true;
  }
  if(edge) min=-3;
  return Math.max(-3,Math.min(min,h-4));
}

/* surface colouring */
function surfColor(x,z,h){
  const r=hash2(x*1.31,z*0.77);
  if(x>=QX0&&x<=QX1&&z>=-12&&z<=-6) return r>0.5?PAL.cobble:(r>0.22?PAL.tarmac:0x8a857e);
  if(z>=-14&&z<=-12) return r>0.55?PAL.cobble:0x6f6a63;
  if(h<=2) return r>0.4?PAL.sand:PAL.wet;
  let slope=0;
  for(const [dx,dz] of [[1,0],[-1,0],[0,1],[0,-1]]){
    if(LAND.has(K(x+dx,z+dz))) slope=Math.max(slope,Math.abs(h-LAND.get(K(x+dx,z+dz)))); else slope=Math.max(slope,2);
  }
  if(slope>=3) return r>0.5?PAL.rock:PAL.rockD;
  if(z<=-30) return r>0.55?PAL.heather:PAL.grassC;
  if(z<-22) return r>0.72?PAL.field:(r>0.36?PAL.grassC:PAL.grassB);
  return r>0.6?PAL.grassB:PAL.grassA;
}
function hedgerow(x,z,h){ return z<-20 && z>-37 && h>5 && hash2(x*2.13,z*3.71)>0.93; }

for(const [k,h] of LAND){
  const [x,z]=k.split(',').map(Number);
  const y0=fillDepth(x,z,h);
  for(let y=y0;y<=h;y++){
    let c;
    if(y===h) c=surfColor(x,z,h);
    else if(y>=h-2) c=(c=PAL.stoneD, hash2(x+z,y)>0.6?PAL.rockD:PAL.stoneD);
    else c=PAL.rockD;
    put('world',x,y,z,c,1,1,1,y===h?0.13:0.07);
  }
  if(hedgerow(x,z,h)) put('world',x,h+1,z,0x33462f,1,1.6,1,0.1);
  // trees
  if(h>3&&h<12&&z<-15&&z>-36&&hash2(x*5.7,z*9.3)>0.955 && surfColor(x,z,h)!==PAL.rock){
    const t=hh(x,z,3);
    put('world',x,h+1,z,0x4c3a26,1,2,1,0.08);
    for(let a=-1;a<=1;a++)for(let b=-1;b<=1;b++)for(let cy=0;cy<2;cy++){
      if(Math.abs(a)+Math.abs(b)+cy>3 && t>0.4) continue;
      put('world',x+a,h+3+cy,z+b, t>0.55?0x3f6a3c:0x4d7845,1,1,1,0.12);
    }
  }
}

/* ============================================================
   quay, seawall, harbour fixtures
   ============================================================ */
const QT=2;                                   // quay surface voxel (top face 2.5)
fill('world',QX0,QX1,-2,QT,-6,PAL.stoneD,0.1);          // seawall
fill('world',QX0,QX1,QT,QT,-5,0x6d6a66,0.12);           // apron lip
fill('world',QX0,QX1,-3,-3,-7,0x40474e,0.1);

function house(x0,z0,w,d,h,wall,roof,ridge='z',opt={}){
  const base=(opt.base!==undefined)?opt.base:LAND.get(K(x0,z0))||3;
  pad(x0,x0+w-1,z0,z0+d-1,base);
  shell('town',x0,x0+w-1,base+1,base+h,z0,z0+d-1,wall,0.09);
  // roof
  if(ridge==='z'){
    const cx=x0+(w-1)/2, ridgeH=Math.ceil(w/2);
    for(let i=0;i<w;i++){
      const x=x0+i, up=ridgeH-Math.abs(i-(w-1)/2);
      fill('roof',x,x,base+h+1,base+h+Math.max(1,Math.round(up)),z0-1,z0+d,roof,0.08);
    }
  }else{
    const cz=z0+(d-1)/2, ridgeH=Math.ceil(d/2);
    for(let i=0;i<d;i++){
      const z=z0+i, up=ridgeH-Math.abs(i-(d-1)/2);
      fill('roof',x0-1,x0+w,base+h+1,base+h+Math.max(1,Math.round(up)),z,z,roof,0.08);
    }
  }
  // windows on the street face (+z side) & sides
  for(let x=x0+1;x<x0+w-1;x+=2){
    put(opt.glass==='cool'?'glowC':'glowW',x,base+2,z0+d,1,0.75,1.15,0.28,0);
  }
  // door
  put('town',x0+1,base+1,z0+d,PAL.woodD,0.8,1.6,0.3,0.05);
  if(!opt.noChimney && hash2(x0,z0)>0.35){
    const cxp=x0+(hash2(x0,7)>0.5?0:w-2), cyp=base+h+2;
    fill('town',cxp,cxp+1,cyp,cyp+2,z0+1,z0+2,PAL.brickD,0.08);
    chimneys.push([cxp+0.5,cyp+3,z0+1.5]);
  }
}
const chimneys=[];

/* quay-front buildings */
house(-24,-18,10,5,4,PAL.brick,PAL.slate,'z',{glass:'cool',base:3});
house(-13,-17,6,4,3,PAL.stone,PAL.tile,'z',{base:3});
house(4,-19,6,4,4,PAL.white,PAL.slate,'x',{base:3,noChimney:true});
house(12,-17,7,4,3,PAL.brick,PAL.tile,'z',{base:3});
house(21,-18,8,4,4,PAL.whiteD,PAL.slate,'z',{base:3,glass:'cool'});

/* upper + high streets */
(function rows(){
  const cols=[PAL.white,PAL.brick,PAL.stone,PAL.whiteD];
  const roofs=[PAL.slate,PAL.tile,PAL.roofBlue];
  for(let r=0;r<3;r++){
    const z=-23-r*4, base=4+r;
    let x=-24+r*2;
    while(x<26){
      const w=3+(hash2(x,z)>0.6?2:0);
      const h=base+(hash2(x,z+5)>0.72?1:0);
      house(x,z,w,3,h,cols[(x+z+r*3)%cols.length],roofs[(x+z)%roofs.length],'z',{base});
      x+=w+2;
    }
  }
})();

/* church on the knoll */
(function church(){
  const x0=-9,z0=-33,w=5,d=8,h=6,base=10;
  pad(x0-1,x0+w,z0-1,z0+d+1,base);
  shell('town',x0,x0+w-1,base+1,base+h,z0,z0+d-1,PAL.whiteD,0.08);
  for(let i=0;i<w;i++){ const up=Math.ceil(w/2)-Math.abs(i-(w-1)/2); fill('roof',x0+i,x0+i,base+h+1,base+h+Math.max(1,up),z0-1,z0+d,PAL.slate,0.08); }
  // tower
  const tx=x0+1, tz=z0+d-3;
  shell('town',tx,tx+2,base+h,base+h+8,tz,tz+2,PAL.stone,0.07);
  fill('roof',tx-1,tx+3,base+h+9,base+h+9,tz-1,tz+3,PAL.slate,0.07);
  for(let i=0;i<5;i++) put('town',tx+1,base+h+10+i,tz+1,PAL.slate,1-i*0.18,1,1-i*0.18,0.05);
  put('glowW',tx+1,base+h+7,tz-0.3,1,1.4,0.4,0);
  fill('town',tx,tx+2,base+h+6,base+h+6,tz,tz+2,PAL.iron,0.05);
})();

/* windmill */
const millG=new THREE.Group(); scene.add(millG);
(function mill(){
  const x=27,z=-33,base=LAND.get(K(x,z))||11;
  pad(x-2,x+2,z-2,z+2,base);
  for(let y=1;y<=7;y++){ const r=y<4?1:0; fill('town',x-r,x+1+r,base+y,base+y,z-r,z+1+r,y%2?PAL.stone:PAL.stoneD,0.08); }
  fill('roof',x-1,x+2,base+8,base+8,z-1,z+2,PAL.roofBlue,0.07);
  put('glowW',x,base+4,z-1.3,1,1,0.35,0);
  const blade=new THREE.Group();
  blade.position.set(x+0.5,base+9.2,z+0.5);
  const armGeo=new THREE.BoxGeometry(0.55,8.4,0.22); armGeo.translate(0,4.2,0);
  for(let i=0;i<4;i++){
    const a=new THREE.Mesh(armGeo,new THREE.MeshLambertMaterial({color:i%2?PAL.woodL:PAL.sailS}));
    a.rotation.y=Math.PI/2; a.rotation.z=i*Math.PI/2; a.castShadow=false; blade.add(a);
  }
  const hub=new THREE.Mesh(new THREE.BoxGeometry(0.9,0.9,0.9),new THREE.MeshLambertMaterial({color:PAL.woodD}));
  blade.add(hub); millG.add(blade); millG.userData.blade=blade;
})();

/* harbour clock tower (hands driven by the time slider) */
const clockMesh={arr:[],mesh:null};
(function clock(){
  const x=5,z=-19,base=3;
  shell('town',x,x+2,base+5,base+10,z-1,z+1,PAL.whiteD,0.07);
  fill('roof',x-1,x+3,base+11,base+11,z-2,z+2,PAL.slate,0.07);
  put('town',x+1,base+12,z,1,1.4,1,PAL.slate,0.05);
  // dial on the +z face
  put('world',x+1,base+8.6,z+1.6,PAL.white,3.2,3.2,0.25,0.03);
  for(let i=0;i<4;i++){
    const a=i*Math.PI/2;
    put('world',x+1+Math.sin(a)*1.2,base+8.6+Math.cos(a)*1.2,z+1.75,PAL.iron,0.3,0.3,0.14,0);
  }
  clockMesh.arr=[{x:x+1,y:base+8.6,z:z+1.85,sx:0.32,sy:2.3},{x:x+1,y:base+8.6,z:z+1.9,sx:0.26,sy:1.5}];
})();

/* breakwater + lighthouse */
(function breakwater(){
  for(let z=-6;z<=24;z++){
    const wob=Math.round(Math.sin(z*0.42)*1.0);
    for(let x=-16+wob;x<=-12+wob;x++){
      for(let y=-2;y<=QT;y++) put('world',x,y,z,y===QT?0x7e7974:PAL.rock,1,1,1,0.12);
      if(hash2(x,z)>0.7) put('world',x,-3,z,PAL.rockD,1,1,1,0.12);
    }
  }
  // steps down at shore end
  for(let i=0;i<3;i++) put('world',-14+i,QT-1-i,-5,PAL.stone,1,1,1,0.08);

  // lighthouse at the tip
  const lx=-14,lz=22,base=QT;
  fill('world',lx-2,lx+2,base,base+1,lz-2,lz+2,PAL.stoneD,0.08);
  let r=2;
  for(let y=base+2;y<=base+11;y++){
    if(y%3===0) r=Math.max(1,r-1);
    for(let x=lx-r;x<=lx+r;x++) for(let z=lz-r;z<=lz+r;z++){
      const e=(x===lx-r||x===lx+r||z===lz-r||z===lz+r);
      if(!e) continue;
      const band=Math.floor((y-base)/2)%2===0;
      put('world',x,y,z,band?PAL.white:PAL.red,1,1,1,0.07);
    }
  }
  fill('world',lx-2,lx+2,base+12,base+12,lz-2,lz+2,PAL.iron,0.05);      // gallery
  fill('lamp',lx-1,lx+1,base+13,base+14,lz-1,lz+1,PAL.lamp===undefined?0xffd27a:0xffd27a,0);
  shell('world',lx-1,lx+1,base+13,base+14,lz-1,lz+1,PAL.iron,0.05);
  put('lamp',lx,base+13.6,lz,PAL.glass,1.4,1.4,1.4,0);
  for(let i=0;i<3;i++) put('world',lx,base+15+i,lz,PAL.iron,1-i*0.3,1,1-i*0.3,0.05);

  const lampY=base+13.5;
  beamGroup.position.set(lx,lampY,lz);
  const coneGeo=new THREE.ConeGeometry(9,120,20,1,true);
  coneGeo.rotateX(-Math.PI/2); coneGeo.translate(0,0,-60);
  for(let i=0;i<2;i++){
    const c=new THREE.Mesh(coneGeo.clone(),M.beam);
    c.rotation.y=i*Math.PI; c.renderOrder=6; beamGroup.add(c);
  }
  const sl=new THREE.SpotLight(0xffe3ad,0,240,0.34,0.55,2);
  sl.position.set(0,0,0);
  sl.target.position.set(0,0,-1);
  beamGroup.add(sl,sl.target);
  beamGroup.userData.light=sl;
  lampLight(lx,lampY,lz,60,46);
})();

/* east pier + beacon */
(function pier(){
  for(let z=-6;z<=14;z++){
    for(let x=23;x<=25;x++) for(let y=-2;y<=QT;y++) put('world',x,y,z,y===QT?PAL.cobble:PAL.rock,1,1,1,0.12);
  }
  shell('world',23,25,QT+1,QT+3,13,14,PAL.whiteD,0.07);
  put('lamp',24,QT+4,13.6,PAL.red,1.2,1.2,1.2,0);
  lampLight(24,QT+4,13,34,22);
  fill('world',23,25,QT+1,QT+2,10,11,PAL.iron,0.06); // beacon frame
})();

/* bollards, lamps, crates, stalls, crane */
const pools=[];
function pool(x,y,z,r){
  const g=new THREE.CircleGeometry(r,20); g.rotateX(-Math.PI/2);
  const m=new THREE.Mesh(g,M.pool); m.position.set(x,y+0.06,z); m.renderOrder=5; scene.add(m); pools.push(m);
}
function streetLamp(x,z,lit){
  for(let y=QT+1;y<=QT+4;y++) put('world',x,y,z,PAL.iron,0.42,1,0.42,0.05);
  put('world',x,QT+5,z,PAL.iron,1.2,0.3,0.3,0.05);
  put('lamp',x,QT+5,z,PAL.glass,0.9,1.0,0.9,0);
  put('world',x,QT+6,z,PAL.iron,1.1,0.5,1.1,0.05);
  if(lit) lampLight(x,QT+5,z,40,26);
  pool(x,QT+0.5,z,6);
}
for(let x=QX0+4;x<=QX1-4;x+=8) streetLamp(x,-8,[QX0+4,QX0+20,QX1-12].includes(x));
for(let x=QX0+2;x<=QX1-2;x+=6) put('world',x,QT+1,-7,PAL.woodD,0.7,1.2,0.7,0.1);

function barrel(x,z){ put('world',x,QT+1,z,PAL.wood,0.85,1.1,0.85,0.1); put('world',x,QT+2,z,PAL.woodD,0.9,0.2,0.9,0.06); }
function crate(x,z,h=1,c=PAL.cart){ for(let i=0;i<h;i++) put('world',x,QT+1+i,z,c,1.2,1,1.2,0.1); }
(function quayProps(){
  for(let i=0;i<12;i++){ const x=QX0+6+Math.floor(hash2(i,11)*22), z=-9-Math.floor(hash2(i,3)*2); crate(x,z,1+(hash2(i,7)>0.6?2:0), hash2(i,2)>0.5?PAL.cart:PAL.woodD); }
  for(let i=0;i<7;i++) barrel(QX0+9+Math.floor(hash2(i,21)*20),-10);
  // fish market stalls
  for(let i=0;i<4;i++){
    const x=-6+i*6;
    for(let a=0;a<4;a++) put('world',x+a,QT+1,-11,PAL.woodD,0.4,2,0.4,0.05);
    for(let a=0;a<4;a++) fill('world',x-0.5,x+3.5,QT+3,QT+3,-11,-11,a%2?PAL.white:PAL.red,0.06);
    put('roof',x,QT+4,-11,PAL.slate,4,0.4,1.4,0.05);
    put('world',x+1,QT+2,-11,PAL.cool,1.4,0.5,0.9,0.06);
  }
  // cart
  const cx=16,cz=-9;
  fill('world',cx,cx+3,QT+1,QT+2,cz,cz+1,PAL.cart,0.08);
  put('world',cx+0.6,QT,cz+2,PAL.woodD,1.4,0.2,1.4,0.05);
  put('world',cx+3.2,QT,cz+2,PAL.woodD,1.4,0.2,1.4,0.05);
  put('world',cx-1,QT+3,cz,PAL.woodL,1.2,1,1.2,0.08);
  // net drying frames
  for(let i=0;i<3;i++) fill('world',-20+i,-20+i,QT+1,QT+3,-9,-9,PAL.rope,0.08);
})();

/* quayside crane (derrick swings) */
const craneG=new THREE.Group(); scene.add(craneG);
(function crane(){
  const x=-15,z=-10;
  fill('world',x,x+1,QT+1,QT+6,z,z+1,PAL.woodD,0.08);
  put('world',x-2,QT+6,z,PAL.woodD,0.45,0.45,0.45,0.05);
  put('world',x+3,QT+6,z,PAL.woodD,0.45,0.45,0.45,0.05);
  fill('roof',x-2,x+3,QT+7,QT+7,z-0.5,z+1.5,PAL.slate,0.06);
  const arm=new THREE.Group(); arm.position.set(x+0.5,QT+5.5,z+0.5); craneG.add(arm);
  const armLen=11;
  const ag=new THREE.BoxGeometry(0.4,0.4,armLen); ag.translate(0,0,-armLen/2);
  const am=new THREE.Mesh(ag,new THREE.MeshLambertMaterial({color:PAL.woodL}));
  am.rotation.x=-0.55; am.castShadow=true; arm.add(am);
  const block=new THREE.Mesh(new THREE.BoxGeometry(0.5,0.5,0.5),new THREE.MeshLambertMaterial({color:PAL.iron}));
  arm.add(block);
  const crateM=new THREE.Mesh(new THREE.BoxGeometry(1.6,1.6,1.6),new THREE.MeshLambertMaterial({color:PAL.cart}));
  crateM.position.set(0,-4.5,0); crateM.castShadow=true; arm.add(crateM);
  const lg=new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(0,0,0),new THREE.Vector3(0,-3.7,0)]);
  arm.add(new THREE.Line(lg,M.rope2));
  craneG.userData.arm=arm;
})();

/* slipway / shipyard */
(function slipway(){
  const x=34,z=-8;
  for(let i=0;i<6;i++) fill('world',x,x+4,QT-Math.ceil(i/2),QT-Math.ceil(i/2),z-i,z-i,PAL.wood,1,1,1,0.07);
  for(let i=0;i<4;i++) put('world',x+1,QT+2+i,z-3,PAL.woodD,0.5,1,0.5,0.06);
  fill('world',x,x+3,QT+3,QT+5,z-3,z-5,PAL.hull,1,1,1,0.08);
  put('world',x+1,QT+6,z-4,PAL.mast,1,6,1,0.06);
})();

/* ============================================================
   sea
   ============================================================ */
const SEA={x0:-56,x1:56,z0:-46,z1:66};
const seaPlane=new THREE.Mesh(new THREE.PlaneGeometry(1600,1600),M.sea);
seaPlane.rotation.x=-Math.PI/2; seaPlane.position.y=-0.45; scene.add(seaPlane);

const wc=[];
for(let x=SEA.x0;x<=SEA.x1;x++) for(let z=SEA.z0;z<=SEA.z1;z++){
  if(isLand(x,z)) continue;
  let shore=0;
  for(let dx=-1;dx<=1;dx++) for(let dz=-1;dz<=1;dz++) if(isLand(x+dx,z+dz)) shore++;
  wc.push({x,z,ph:hash2(x,z)*6.283,shade:hash2(z,x),shore});
}
const waterMesh=build('waterseed',M.water,false,false,scene,true);
{ // replace placeholder with real water instances
  const arr=wc;
  const geo=new THREE.BoxGeometry(1,1,1);
  const m=new THREE.InstancedMesh(geo,M.water,arr.length);
  m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  m.frustumCulled=false; m.receiveShadow=false; m.castShadow=false;
  scene.add(m); VOXELS+=arr.length;
  const d=new THREE.Object3D(),c=new THREE.Color();
  for(let i=0;i<arr.length;i++){ d.position.set(arr[i].x,0,arr[i].z); d.updateMatrix(); m.setMatrixAt(i,d.matrix); m.setColorAt(i,c.setHex(PAL.sea)); }
  window.__water=m;
}
const WM=window.__water; delete window.__water; LAYERS.delete('waterseed');

/* shore foam */
const foamArr=[];
for(const c of wc){ if(c.shore>=1){ foamArr.push({x:c.x,z:c.z,ph:hash2(c.x,c.z)*6.2}); } }
const foamMesh=(function(){
  const m=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),new THREE.MeshLambertMaterial({color:PAL.foam,transparent:true,opacity:0.8}),foamArr.length);
  m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); m.frustumCulled=false; scene.add(m); VOXELS+=foamArr.length; return m;
})();

/* buoys */
const buoyG=new THREE.Group(); scene.add(buoyG);
(function buoys(){
  const defs=[[2,26,PAL.red],[9,34,PAL.green],[-8,40,PAL.red]];
  for(const [x,z,col] of defs){
    const g=new THREE.Group(); g.position.set(x,0,z);
    g.add(new THREE.Mesh(new THREE.BoxGeometry(1.2,1.4,1.2),new THREE.MeshLambertMaterial({color:col})));
    const t=new THREE.Mesh(new THREE.BoxGeometry(0.3,2,0.3),new THREE.MeshLambertMaterial({color:PAL.iron}));
    t.position.y=1.7; g.add(t);
    const l=new THREE.Mesh(new THREE.BoxGeometry(0.6,0.6,0.6),new THREE.MeshLambertMaterial({color:PAL.glass,emissive:0xffc266,emissiveIntensity:0}));
    l.position.y=2.8; g.add(l); buoyG.add(g);
  }
})();

/* ============================================================
   the ship
   ============================================================ */
const shipG=new THREE.Group(); shipG.position.set(0,3.4,6); shipG.rotation.y=0.26; scene.add(shipG);
const HB=[1.2,1.9,2.6,3.1,3.5,3.8,4.0,4.1,4.2,4.3,4.3,4.4,4.4,4.4,4.3,4.3,4.2,4.0,3.7,3.3,2.9,2.4,1.9,1.4,1.0,0.6,0.3,0.0];
const hb=z=>Math.max(0,Math.round(HB[clamp(z,-13,14)+13]));

(function hull(){
  for(let z=-13;z<=14;z++){
    const hw=hb(z);
    if(hw===0){ put('ship',0,-1,z,PAL.tar,1,2,1,0.05); put('ship',0,4,z,PAL.woodL,0.8,1,0.8,0.06); continue; }
    for(let y=-2;y<=3;y++){
      for(let x=-hw;x<=hw;x++){
        const rim=Math.abs(x)===hw;
        if(!(rim||y<=0||z<=-12||z>=13)) continue;
        let c = y<=-1?PAL.tar : (y===0?PAL.stripe : (y===3?PAL.woodD:PAL.hull));
        if(y===2 && rim) c=(z%3===0)?PAL.stripe:PAL.hull;
        put('ship',x,y,z,c,1,1,1,0.07);
      }
    }
    for(let x=-hw;x<=hw;x++) put('ship',x,4,z,PAL.wood,1,1,1,0.08);
    if(hw>0){ put('ship',-hw,5,z,PAL.woodD,1,1,1,0.06); put('ship',hw,5,z,PAL.woodD,1,1,1,0.06); }
  }
  // rails fore & aft
  for(let x=-1;x<=1;x++){ put('ship',x,5,13,PAL.woodL,1,0.7,1,0.05); put('ship',x,5,-13,PAL.woodL,1,0.7,1,0.05); }
  // quarterdeck + cabin
  for(let z=-12;z<=-4;z++){ const hw=hb(z);
    for(let x=-hw+1;x<=hw-1;x++) put('ship',x,5,z,PAL.woodL,1,0.5,1,0.07);
    if(hw>1){ put('ship',-hw,6,z,PAL.woodD,1,1,1,0.06); put('ship',hw,6,z,PAL.woodD,1,1,1,0.06); }
  }
  for(let z=-11;z<=-5;z++){ put('glowW',-hb(z),6,z,PAL.glass,0.3,0.9,1.1,0); put('glowW',hb(z),6,z,PAL.glass,0.3,0.9,1.1,0); }
  for(let x=-1;x<=1;x++) put('glowW',x,6,-13,PAL.glass,1,1,0.3,0);
  fill('ship',-2,2,6,7,-12,-8,PAL.hullD,0.06);
  put('ship',0,8,-11,PAL.woodD,3,0.5,3,0.05);
  // forecastle
  for(let z=6;z<=11;z++){ const hw=hb(z);
    for(let x=-hw+1;x<=hw-1;x++) put('ship',x,5,z,PAL.woodL,1,0.45,1,0.07);
    if(hw>0){ put('ship',-hw,6,z,PAL.woodD,1,1,1,0.06); put('ship',hw,6,z,PAL.woodD,1,1,1,0.06); }
  }
  // deck furniture
  put('ship',0,5.2,2,PAL.woodD,2.4,0.3,2.4,0.06);
  put('ship',-2,5.4,-1,PAL.wood,0.9,0.9,0.9,0.08);
  put('ship',2,5.4,0,PAL.wood,0.9,0.9,0.9,0.08);
  put('ship',0,5.6,-3,PAL.iron,1.4,0.5,1.4,0.05);          // capstan
  fill('ship',-1,1,5.4,5.6,8,10,PAL.woodD,0.06);            // boat stowed forward
  put('ship',-4,5.4,-6,PAL.woodL,0.8,0.8,0.8,0.08);
  put('ship',4,5.4,-7,PAL.woodL,0.8,0.8,0.8,0.08);
  // figurehead
  put('ship',0,3,15,PAL.white,0.9,1.6,0.9,0.05);
  put('ship',0,2,14.4,PAL.stripe,1,1,1,0.05);
  // stern lanterns
  const sl1=new THREE.Mesh(new THREE.BoxGeometry(0.8,1,0.8),new THREE.MeshLambertMaterial({color:0x2a2418,emissive:0xffc266,emissiveIntensity:0}));
  sl1.position.set(-1.6,7,-13.4); shipG.add(sl1);
  const sl2=sl1.clone(); sl2.position.set(1.6,7,-13.4); shipG.add(sl2);
  const pl1=new THREE.PointLight(0xffca72,0,22,2); pl1.position.set(0,7,-14); shipG.add(pl1);
  shipG.userData.lanterns=[sl1,sl2]; shipG.userData.lampLight=pl1;

  // masts
  const masts=[{z:7,top:21},{z:-1,top:26},{z:-9,top:18}];
  for(const m of masts){
    for(let y=4;y<=m.top;y++) put('ship',0,y,m.z,(y%4===0)?PAL.mastD:PAL.mast,1,1,1,0.06);
    put('ship',0,m.top+1,m.z,PAL.mast,0.5,1,0.5,0.05);
  }
  // crow's nest
  fill('ship',-1.6,1.6,21,21,-1.6,-1.6,PAL.woodD,0.05);
  for(let a=-1;a<=1;a+=2){ put('ship',a*1.8,22,-1,PAL.woodD,0.3,1.2,0.3,0.05); }
})();

/* yards, sails, furled sails */
const YARDS=[
  {z:7, y:12,hl:6,  s:5},  {z:7, y:17.5,hl:4.5,s:4},
  {z:-1,y:13,hl:7.5,s:6.5},{z:-1,y:19,hl:6,s:5},{z:-1,y:23.5,hl:4,s:3.5},
  {z:-9,y:12,hl:5,  s:4.5},{z:-9,y:16,hl:3.5,s:3},
];
(function canvas(){
  for(const Y of YARDS){
    for(let x=-Y.hl;x<=Y.hl;x++){
      const up=(Math.abs(x)/Y.hl)*1.1;
      put('ship',x,Y.y+up,Y.z,PAL.mastD,1,0.7,0.7,0.05);
    }
    // full sail
    const band=(Y.s>6);
    for(let x=-Y.hl;x<=Y.hl;x++){
      const t=(x+Y.hl)/(2*Y.hl);
      const bulge=Math.sin(Math.PI*t)*(1.5);
      const yTop=Math.round(Y.y-0.9+ (Math.abs(x)/Y.hl)*0.8);
      const yBot=Math.round(Y.y-Y.s*(1-0.16*Math.sin(Math.PI*t)));
      for(let y=yBot;y<=yTop;y++){
        const c = (band && (y-yBot)===2)?PAL.band : (t<0.48?PAL.sail:PAL.sailS);
        put('sails',x,y,Y.z+bulge,c,1,1,0.5,0.05);
      }
    }
    // furled
    for(let x=-Y.hl;x<=Y.hl;x++) put('furled',x,Y.y-1,Y.z,PAL.sail,1,0.55,1.35,0.05);
  }
  // jib
  const tack=[20,6.4], head=[7,17], clew=[12,9.5];
  for(let i=0;i<=16;i++){
    const s=i/16;
    const z1=lerp(tack[0],head[0],s), y1=lerp(tack[1],head[1],s);
    const z2=lerp(z1,clew[0],Math.sin(Math.PI*s)*0.9), y2=lerp(y1,clew[1],Math.sin(Math.PI*s)*0.9);
    const bulge=Math.sin(Math.PI*s)*1.4;
    for(let z=Math.round(z2);z<=Math.round(z1);z++) put('sails',bulge,Math.round(y1),z,PAL.sail,1,1,0.5,0.05);
  }
  // bowsprit + jib-boom
  for(let i=0;i<7;i++) put('ship',0,5+Math.floor(i/2),15+i,PAL.mast,1,0.8,1,0.05);
})();

/* standing rigging */
(function rig(){
  const pts=[];
  const add=(a,b)=>{pts.push(a[0],a[1],a[2],b[0],b[1],b[2]);};
  for(const Y of YARDS){
    const hw=hb(Y.z);
    for(const s of [-1,1]){
      add([s*Y.hl,Y.y+1,Y.z],[s*Math.max(1,hw),4.4,Y.z]);
      add([s*Y.hl,Y.y+1,Y.z],[s*Math.max(1,hw),5.4,Y.z+3]);
      add([s*Y.hl,Y.y+1,Y.z],[s*Math.max(1,hw),5.4,Y.z-3]);
    }
  }
  add([0,21,7],[0,5.6,13]); add([0,26,-1],[0,21,7]); add([0,26,-1],[0,6,-12.6]);
  add([0,18,-9],[0,6.6,-12.6]); add([0,18,-9],[0,12,-1]);
  add([0,12.4,-1],[0,5.6,7]);
  add([0,21.6,7],[2,6.4,20]); add([2,6.4,20],[0,17,7]);
  add([-YARDS[0].hl,YARDS[0].y+1,7],[-4,4.6,11]); add([YARDS[0].hl,YARDS[0].y+1,7],[4,4.6,11]);
  const g=new THREE.BufferGeometry();
  g.setAttribute('position',new THREE.Float32BufferAttribute(pts,3));
  const ls=new THREE.LineSegments(g,M.rope); ls.frustumCulled=false; shipG.add(ls);
})();

/* ensign (animated) */
const flagArr=[];
for(let fx=0;fx<8;fx++) for(let fy=0;fy<5;fy++){
  const cross=(fy===2||fx===3)?PAL.white:PAL.red;
  flagArr.push({x:fx,y:fy,z:0,hex:cross,base:0});
}
const flagMesh=(function(){
  const m=new THREE.InstancedMesh(new THREE.BoxGeometry(1,0.72,0.18),new THREE.MeshLambertMaterial({side:THREE.DoubleSide}),flagArr.length);
  m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); m.frustumCulled=false; shipG.add(m); VOXELS+=flagArr.length;
  const c=new THREE.Color();
  flagArr.forEach((f,i)=>m.setColorAt(i,c.setHex(f.hex)));
  return m;
})();
flagMesh.position.set(0.6,26.4,-1);

const sailMesh=build('sails',M.sail,true,false,shipG);
const furlMesh=build('furled',M.sail,true,false,shipG);
furlMesh.visible=false;

/* anchor line + wake */
const anchorLine=(function(){
  const g=new THREE.BufferGeometry();
  g.setAttribute('position',new THREE.Float32BufferAttribute([0,0,0,0,0,0],3));
  const l=new THREE.Line(g,M.rope2); l.frustumCulled=false; scene.add(l); return l;
})();
const wakeArr=[]; for(let i=0;i<44;i++) wakeArr.push({t:i/44});
const wakeMesh=(function(){
  const m=new THREE.InstancedMesh(new THREE.BoxGeometry(1,0.35,1),new THREE.MeshLambertMaterial({color:PAL.foam}),wakeArr.length);
  m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); m.frustumCulled=false; m.visible=false; scene.add(m); VOXELS+=wakeArr.length; return m;
})();

/* ============================================================
   boats, tender, folk, gulls
   ============================================================ */
const boatsG=new THREE.Group(); scene.add(boatsG);
function smallBoat(x,z,col,len=7){
  const g=new THREE.Group(); g.position.set(x,0.1,z);
  fill('tmp',0,0,0,0,0,0,col,0);
  const bm=new THREE.MeshLambertMaterial({color:col});
  for(let i=0;i<len;i++){
    const h=(i===0||i===len-1)?1:2;
    const b=new THREE.Mesh(new THREE.BoxGeometry(1.3,h,1),bm);
    b.position.set(0,-0.2+i*0.12,i-len/2); b.castShadow=true; g.add(b);
  }
  const m=new THREE.Mesh(new THREE.BoxGeometry(0.32,9,0.32),new THREE.MeshLambertMaterial({color:PAL.mast}));
  m.position.set(0,4,-0.6); m.castShadow=true; g.add(m);
  const s=new THREE.Mesh(new THREE.BoxGeometry(0.3,4,3.4),new THREE.MeshLambertMaterial({color:PAL.sailS,side:THREE.DoubleSide}));
  s.position.set(0.2,4.4,0.4); g.add(s);
  g.userData.sail=s;
  boatsG.add(g); return g;
}
[-19,-7,9,20].forEach((x,i)=>smallBoat(x,-4,i%2?PAL.white:PAL.brick));

const tenderG=new THREE.Group(); scene.add(tenderG);
(function tender(){
  const bm=new THREE.MeshLambertMaterial({color:PAL.woodL});
  for(let i=0;i<5;i++){ const b=new THREE.Mesh(new THREE.BoxGeometry(1.1,0.8,1),bm); b.position.set(0,-0.1,i-2); tenderG.add(b); }
  for(const dz of [-1,1]){
    const f=figure(PAL.coatB); f.position.set(0,0.4,dz); tenderG.add(f);
    const o=new THREE.Mesh(new THREE.BoxGeometry(0.2,0.2,2.6),new THREE.MeshLambertMaterial({color:PAL.woodD}));
    o.position.set(dz*1.2,0.75,0.4); o.rotation.y=dz*0.5; o.userData.oar=true; tenderG.add(o);
  }
})();

function figure(coat){
  const g=new THREE.Group();
  const legL=new THREE.Mesh(new THREE.BoxGeometry(0.34,0.7,0.36),M.hat);
  legL.position.set(-0.19,0.35,0); const legR=legL.clone(); legR.position.x=0.19;
  const body=new THREE.Mesh(new THREE.BoxGeometry(0.72,0.9,0.5),new THREE.MeshLambertMaterial({color:coat}));
  body.position.y=1.1;
  const head=new THREE.Mesh(new THREE.BoxGeometry(0.5,0.45,0.45),M.skin); head.position.y=1.72;
  const cap=new THREE.Mesh(new THREE.BoxGeometry(0.58,0.2,0.52),M.hat); cap.position.y=1.98;
  g.add(legL,legR,body,head,cap); g.userData.legs=[legL,legR]; g.castShadow=true;
  g.traverse(o=>{o.castShadow=true;});
  return g;
}
const walkers=[];
[-22,-14,-3,6,17,26].forEach((x,i)=>{ const f=figure([PAL.coatA,PAL.coatB,PAL.coatC][i%3]); f.position.set(x,QT+0.6,-8-Math.floor(hash2(x,3)*3)); walkers.push({f,ph:hash2(x,9)*6.2}); });
const stroll=figure(PAL.coatC); stroll.position.set(-8,QT+0.6,-8); scene.add(stroll);
const deckFolk=[[-3,5.2,3],[2,5.2,-3],[0,6,-9]].map(([x,y,z])=>{ const f=figure(PAL.coatA); f.position.set(x,y,z); shipG.add(f); return f; });

const gulls=[];
(function makeGulls(){
  const body=new THREE.BoxGeometry(0.9,0.5,1.4);
  const wg=new THREE.BoxGeometry(2.6,0.16,0.7); wg.translate(1.3,0,0);
  const wgm=new THREE.BoxGeometry(2.6,0.16,0.7); wgm.translate(-1.3,0,0);
  for(let i=0;i<7;i++){
    const g=new THREE.Group();
    const b=new THREE.Mesh(body,M.gull); g.add(b);
    const wl=new THREE.Mesh(wg,M.gull), wr=new THREE.Mesh(wgm,M.gull); g.add(wl,wr);
    g.userData={wl,wr,r:16+hash2(i,4)*22,cx:(hash2(i,2)-0.5)*40,cz:8+hash2(i,8)*22,y:12+hash2(i,11)*13,sp:0.24+hash2(i,6)*0.2,ph:hash2(i,13)*6.28};
    scene.add(g); gulls.push(g);
  }
})();

/* ============================================================
   clouds, smoke, rain
   ============================================================ */
const cloudsG=new THREE.Group(); scene.add(cloudsG);
(function clouds(){
  for(let c=0;c<12;c++){
    const cx=-80+hash2(c,1)*160, cz=-50+hash2(c,2)*110, cy=34+hash2(c,3)*16;
    const w=4+Math.floor(hash2(c,4)*6), d=3+Math.floor(hash2(c,5)*4), h=2+Math.floor(hash2(c,6)*2);
    for(let x=-w;x<=w;x++) for(let z=-d;z<=d;z++) for(let y=0;y<=h;y++){
      const r=Math.sqrt((x*x)/(w*w+1)+(z*z)/(d*d+1))+y*0.32;
      if(r>1.25 && hash2(x+c*7,z+c*3)>0.4) continue;
      put('clouds',cx+x,cy+y,cz+z,0xffffff,1.7,1,1.7,0.03);
    }
  }
})();
const cloudMesh=build('clouds',M.cloud,false,false,cloudsG);

const smokeMesh=(function(){
  const m=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),M.smoke,130);
  m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); m.frustumCulled=false; scene.add(m); VOXELS+=130; return m;
})();
const puffs=[]; for(let i=0;i<130;i++) puffs.push({live:false,x:0,y:0,z:0,age:0,life:3});
let puffTimer=0, puffIdx=0;

const rainMesh=(function(){
  const m=new THREE.InstancedMesh(new THREE.BoxGeometry(0.14,1.9,0.14),M.rain,760);
  m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); m.frustumCulled=false; m.visible=false; scene.add(m); VOXELS+=760; return m;
})();
const drops=[]; for(let i=0;i<760;i++) drops.push({x:(Math.random()-0.5)*150,y:Math.random()*70,z:(Math.random()-0.5)*150});

/* clock hands mesh */
clockMesh.mesh=(function(){
  const m=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),new THREE.MeshLambertMaterial({color:PAL.iron}),2);
  m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); m.frustumCulled=false; scene.add(m); VOXELS+=2; return m;
})();

/* mooring ropes from bollards to fishing boats */
(function ropes(){
  const pts=[];
  for(const bx of [-19,-7,9,20]){ pts.push(bx,QT+1.4,-6, bx,0.9,-4.2); }
  const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.Float32BufferAttribute(pts,3));
  const l=new THREE.LineSegments(g,M.rope2); l.frustumCulled=false; scene.add(l);
})();

/* ============================================================
   sky (canvas gradient + sprites + stars)
   ============================================================ */
const skyCv=document.createElement('canvas'); skyCv.width=8; skyCv.height=256;
const sctx=skyCv.getContext('2d');
const skyTex=new THREE.CanvasTexture(skyCv); skyTex.colorSpace=THREE.SRGBColorSpace;
const skyMesh=new THREE.Mesh(new THREE.SphereGeometry(560,32,24),
  new THREE.MeshBasicMaterial({map:skyTex,side:THREE.BackSide,depthWrite:false,depthTest:false,fog:false}));
skyMesh.renderOrder=-30; scene.add(skyMesh);

function radialTex(inner,mid){
  const c=document.createElement('canvas'); c.width=c.height=128;
  const g=c.getContext('2d').createRadialGradient(64,64,2,64,64,64);
  g.addColorStop(0,'rgba(255,255,255,1)'); g.addColorStop(inner,'rgba(255,240,205,.85)');
  g.addColorStop(mid,'rgba(255,200,130,.28)'); g.addColorStop(1,'rgba(255,170,90,0)');
  const ctx=c.getContext('2d'); ctx.fillStyle=g; ctx.fillRect(0,0,128,128);
  const t=new THREE.CanvasTexture(c); t.colorSpace=THREE.SRGBColorSpace; return t;
}
const sunCore=new THREE.Sprite(new THREE.SpriteMaterial({map:radialTex(.12,.42),transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,fog:false}));
sunCore.scale.set(46,46,1); sunCore.renderOrder=-25; scene.add(sunCore);
const sunHalo=new THREE.Sprite(new THREE.SpriteMaterial({map:radialTex(.05,.2),transparent:true,opacity:.5,depthWrite:false,blending:THREE.AdditiveBlending,fog:false}));
sunHalo.scale.set(210,210,1); sunHalo.renderOrder=-26; scene.add(sunHalo);
const moonCore=new THREE.Sprite(new THREE.SpriteMaterial({map:radialTex(.3,.6),transparent:true,opacity:0,depthWrite:false,blending:THREE.AdditiveBlending,fog:false,color:0xdfe9ff}));
moonCore.scale.set(26,26,1); moonCore.renderOrder=-24; scene.add(moonCore);

const stars=(function(){
  const N=520,pos=new Float32Array(N*3);
  for(let i=0;i<N;i++){
    const u=Math.random()*Math.PI*2, v=Math.acos(Math.random()*0.92);
    pos[i*3]=Math.sin(v)*Math.cos(u)*500; pos[i*3+1]=Math.abs(Math.cos(v))*500+20; pos[i*3+2]=Math.sin(v)*Math.sin(u)*500;
  }
  const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));
  const p=new THREE.Points(g,new THREE.PointsMaterial({color:0xffffff,size:1.9,sizeAttenuation:false,transparent:true,opacity:0,depthWrite:false,fog:false,blending:THREE.AdditiveBlending}));
  p.renderOrder=-27; p.frustumCulled=false; scene.add(p); return p;
})();

function paintSky(top,mid,hor,below){
  const g=sctx.createLinearGradient(0,0,0,256);
  g.addColorStop(0,top); g.addColorStop(0.40,mid); g.addColorStop(0.505,hor);
  g.addColorStop(0.58,below); g.addColorStop(1,'#0b1a26');
  sctx.fillStyle=g; sctx.fillRect(0,0,8,256);
  skyTex.needsUpdate=true;
}

/* ============================================================
   day cycle
   ============================================================ */
const hexToCol=h=>new THREE.Color(h);
const KEYS=[
 {t:0.00,name:'Dawn',       hour:5.3, top:'#12304a',mid:'#5f7f96',hor:'#e8ab6c',below:'#8f6b55',alt:7, azi:118, sun:1.05, sunCol:'#ffd6a2', hSky:'#8fb0cc',hGr:'#3c4a52',hemi:0.42, fog:'#c9a17c', fFar:250, night:0.16,lamp:0.62,sea:0x2d5d76},
 {t:0.22,name:'Morning',    hour:8.6, top:'#2f6f9e',mid:'#8fc0d8',hor:'#d3e8ef',below:'#93b7c4',alt:34, azi:74,  sun:2.15, sunCol:'#fff2d2', hSky:'#aad4e9',hGr:'#5a6d56',hemi:0.62, fog:'#c3dfe8', fFar:285, night:0,    lamp:0.12,sea:0x317f9b},
 {t:0.50,name:'Midday',     hour:12.8,top:'#2f7ab8',mid:'#7fb4d8',hor:'#dbecf4',below:'#a6c6d4',alt:66, azi:14,  sun:2.55, sunCol:'#ffffff', hSky:'#c2e1f3',hGr:'#6f8262',hemi:0.66, fog:'#d6ecf3', fFar:300, night:0,    lamp:0,    sea:0x3585a1},
 {t:0.74,name:'Golden hour',hour:17.7,top:'#3f6f9e',mid:'#a6a9b8',hor:'#f2b978',below:'#9d7656',alt:15, azi:-54, sun:2.0,  sunCol:'#ffc07d', hSky:'#a6c4dc',hGr:'#6b5a44',hemi:0.52, fog:'#e2bb98', fFar:270, night:0.12,lamp:0.4, sea:0x3b7288},
 {t:0.87,name:'Dusk',       hour:20.3,top:'#16273f',mid:'#48536b',hor:'#94607d',below:'#4b3a4c',alt:-4, azi:-84, sun:0.42, sunCol:'#c37f7d', hSky:'#3d5170',hGr:'#2a2b31',hemi:0.34, fog:'#74627a', fFar:230, night:0.62,lamp:1,   sea:0x243a52},
 {t:1.00,name:'Night',      hour:23.2,top:'#060d19',mid:'#0e1c2c',hor:'#14273c',below:'#0d1822',alt:-26,azi:-118,sun:0.1,  sunCol:'#9dbfe2', hSky:'#17293d',hGr:'#13181d',hemi:0.24, fog:'#17283a', fFar:200, night:1,    lamp:1,   sea:0x14263a}
].map(k=>({...k,
  topC:hexToCol(k.top),midC:hexToCol(k.mid),horC:hexToCol(k.hor),belowC:hexToCol(k.below),
  sunCC:hexToCol(k.sunCol),hSkyC:hexToCol(k.hSky),hGrC:hexToCol(k.hGr),fogC:hexToCol(k.fog),seaC:hexToCol(k.sea)}));

const MID=KEYS[2];
function sampleDay(t){
  let i=0; while(i<KEYS.length-2 && t>KEYS[i+1].t) i++;
  const a=KEYS[i],b=KEYS[i+1],u=clamp((t-a.t)/(b.t-a.t),0,1);
  const tmp=new THREE.Color();
  const cl=(ac,bc)=>tmp.copy(ac).lerp(bc,u).clone();
  const alt=lerp(a.alt,b.alt,u), azi=lerp(a.azi,b.azi,u);
  const ar=alt*Math.PI/180, az=azi*Math.PI/180;
  const dir=new THREE.Vector3(Math.sin(az)*Math.cos(ar),Math.sin(ar),Math.cos(az)*Math.cos(ar)).normalize();
  const mar=-alt*Math.PI/180, maz=(azi+180)*Math.PI/180;
  const mdir=new THREE.Vector3(Math.sin(maz)*Math.cos(mar),Math.max(0.08,Math.sin(mar)),Math.cos(maz)*Math.cos(mar)).normalize();
  return {
    name:u<0.5?a.name:b.name, hour:lerp(a.hour,b.hour,u),
    top:cl(a.topC,b.topC),mid:cl(a.midC,b.midC),hor:cl(a.horC,b.horC),below:cl(a.belowC,b.belowC),
    fog:cl(a.fogC,b.fogC),sea:cl(a.seaC,b.seaC),sunCol:cl(a.sunCC,b.sunCC),
    hSky:cl(a.hSkyC,b.hSkyC),hGr:cl(a.hGrC,b.hGrC),hemi:lerp(a.hemi,b.hemi,u),
    sunI:lerp(a.sun,b.sun,u), fFar:lerp(a.fFar,b.fFar,u), night:lerp(a.night,b.night,u),
    lamp:lerp(a.lamp,b.lamp,u), dir, mdir
  };
}
let dayT=0.5, windBase=0.42, squall=0, squallTarget=0, lampMode='auto', lampF=0;
const rainCol=new THREE.Color(0x8fa0b4);

function applyDay(){
  const s=sampleDay(dayT);
  const sq=squall;
  const gTop=s.top.clone().lerp(hexToCol('#5c6a79'),sq*0.8);
  const gMid=s.mid.clone().lerp(hexToCol('#6f7c8b'),sq*0.8);
  const gHor=s.hor.clone().lerp(hexToCol('#8b96a2'),sq*0.8);
  const gBelow=s.below.clone().lerp(hexToCol('#6b7683'),sq*0.8);
  paintSky('#'+gTop.getHexString(),'#'+gMid.getHexString(),'#'+gHor.getHexString(),'#'+gBelow.getHexString());

  const fog=s.fog.clone().lerp(rainCol,sq*0.7);
  scene.fog.color.copy(fog);
  scene.fog.far=lerp(s.fFar,s.fFar*0.6,sq);

  hemi.color.copy(s.hSky.lerp(rainCol,sq*0.6)); hemi.groundColor.copy(s.hGr);
  hemi.intensity=s.hemi*(1-sq*0.28);
  amb.intensity=0.10+0.06*s.night;

  sun.color.copy(s.sunCol.lerp(hexToCol('#b9c6d2'),sq*0.7));
  sun.intensity=s.sunI*(1-sq*0.6);
  sun.position.copy(s.dir).multiplyScalar(200);
  sun.castShadow=s.dir.y>0.035;

  sunCore.position.copy(s.dir).multiplyScalar(430);
  sunHalo.position.copy(s.dir).multiplyScalar(430);
  sunCore.material.opacity=clamp((s.dir.y+0.12)*1.4,0,1)*(1-sq*0.85);
  sunHalo.material.opacity=clamp((s.dir.y+0.2)*0.55,0,0.55)*(1-sq*0.8);
  sunCore.material.color.copy(s.sunCol); sunHalo.material.color.copy(s.sunCol);
  moonCore.position.copy(s.mdir).multiplyScalar(430);
  moonCore.material.opacity=s.night*(1-sq*0.9)*clamp(s.mdir.y*2,0,1);
  stars.material.opacity=s.night*(1-sq)*clamp(s.mdir.y*1.6,0,1)*0.9;

  const ratio=r=>clamp(r,0.05,1.8);
  M.water.color.setRGB(ratio(s.sea.r/MID.sea.r),ratio(s.sea.g/MID.sea.g),ratio(s.sea.b/MID.sea.b));
  M.sea.color.copy(s.sea);
  M.cloud.color.copy(s.sunCol).lerp(new THREE.Color(0xffffff),0.45).lerp(hexToCol('#7d8898'),sq*0.6);
  M.cloud.emissive.copy(s.sunCol).multiplyScalar(0.16*(1-s.night));
  M.smoke.color.copy(fog).lerp(new THREE.Color(0xffffff),0.25);

  lampF = lampMode==='on'?1 : lampMode==='off'?0 : s.lamp;
  const flick=lampF>0?(0.9+Math.sin(time*7.3)*0.04+Math.sin(time*13.1)*0.03):0;
  M.warm.emissiveIntensity=lampF*1.7*flick;
  M.cool.emissiveIntensity=lampF*1.25*flick;
  M.lamp.emissiveIntensity=lampF*2.1*flick;
  for(const p of pools) p.material.opacity=lampF*0.34;
  for(const l of lamps) l.intensity=lampF*l.userData.base*flick;
  beamGroup.userData.light.intensity=lampF*240;
  beamGroup.visible=lampF>0.04;
  M.beam.opacity=lampF*0.3;
  shipG.userData.lanterns.forEach(m=>m.material.emissiveIntensity=lampF*2.2*flick);
  shipG.userData.lampLight.intensity=lampF*26;

  renderer.shadowMap.needsUpdate=true;
}

/* ============================================================
   route for the vessel
   ============================================================ */
const route=new THREE.CatmullRomCurve3([
  new THREE.Vector3(0,0,6), new THREE.Vector3(3,0,20), new THREE.Vector3(12,0,37),
  new THREE.Vector3(28,0,52), new THREE.Vector3(46,0,45), new THREE.Vector3(53,0,27),
  new THREE.Vector3(44,0,15), new THREE.Vector3(31,0,7), new THREE.Vector3(16,0,4)
],true,'catmullrom',0.42);
const routeLen=route.getLength();
const shipState={underway:false, s:0, speed:0, anchored:new THREE.Vector3(0,3.4,6), yaw:0.26, targetYaw:0.26};

/* ============================================================
   controls
   ============================================================ */
const pointers=new Map();
let dragging=false, panMode=false, lastX=0,lastY=0, idle=0, autoDrift=true;
const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
if(reduce) autoDrift=false;

canvas.addEventListener('pointerdown',e=>{
  canvas.setPointerCapture(e.pointerId);
  pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
  dragging=true; panMode=(e.button===2||e.shiftKey);
  lastX=e.clientX; lastY=e.clientY; idle=0; autoDrift=false;
});
canvas.addEventListener('pointermove',e=>{
  if(!pointers.has(e.pointerId)) return;
  pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
  if(pointers.size>=2){
    const p=[...pointers.values()];
    const d=Math.hypot(p[0].x-p[1].x,p[0].y-p[1].y);
    if(canvas._pd) orbit.r=clamp(orbit.r*(canvas._pd/d),22,190);
    canvas._pd=d; return;
  }
  const dx=e.clientX-lastX, dy=e.clientY-lastY; lastX=e.clientX; lastY=e.clientY;
  if(panMode){
    const s=orbit.r*0.0016;
    const fx=Math.sin(orbit.theta), fz=Math.cos(orbit.theta);
    orbit.tx=clamp(orbit.tx-(fx*dy*-1+fz*0)*0,-40,44);
    orbit.tx=clamp(orbit.tx + (-fz*dx - fx*dy)*s, -40, 44);
    orbit.tz=clamp(orbit.tz + ( fx*dx - fz*dy)*s, -30, 60);
  }else{
    orbit.theta-=dx*0.0052;
    orbit.phi=clamp(orbit.phi-dy*0.0045,0.26,1.47);
  }
});
function endPtr(e){ pointers.delete(e.pointerId); if(pointers.size<2) canvas._pd=null; if(!pointers.size) dragging=false; }
canvas.addEventListener('pointerup',endPtr); canvas.addEventListener('pointercancel',endPtr);
canvas.addEventListener('contextmenu',e=>e.preventDefault());
canvas.addEventListener('wheel',e=>{ e.preventDefault(); orbit.r=clamp(orbit.r*(1+e.deltaY*0.0013),22,190); idle=0; autoDrift=false; },{passive:false});
addEventListener('keydown',e=>{
  const k=e.key.toLowerCase();
  if(k==='h'){ document.body.classList.toggle('hud-off'); syncUI(); }
  if(k===' '){ e.preventDefault(); toggleCast(); }
  if(k==='l'){ cycleLamp(); }
  if(k==='s'){ toggleSquall(); }
  if(k==='f'){ toggleSails(); }
  if(k>='1'&&k<='5'){ const keys=['roadstead','quay','mast','light','headland']; setView(keys[+k-1]); }
  if(k==='r'){ autoDrift=!autoDrift; }
});

function setView(name){
  const v=VIEWS[name]; if(!v) return;
  Object.assign(orbit,v); autoDrift=(name==='roadstead'); idle=0;
  document.querySelectorAll('.chip').forEach(c=>c.classList.toggle('sel',c.dataset.v===name));
}

/* ============================================================
   HUD wiring
   ============================================================ */
const el=id=>document.getElementById(id);
const timeR=el('timeR'), windR=el('windR');
function fmtHour(h){ h=((h%24)+24)%24; const m=Math.round((h%1)*60); return String(Math.floor(h)).padStart(2,'0')+':'+String(m).padStart(2,'0'); }
function setVal(node,txt){ if(node.textContent!==txt){ node.textContent=txt; node.classList.remove('pop'); void node.offsetWidth; node.classList.add('pop'); } }
function knots(){ return clamp(2+windEff()*26,0,52); }
function beaufort(k){
  if(k<1) return '0 · calm'; if(k<4) return '1–3 · light air'; if(k<7) return '3 · gentle breeze';
  if(k<11) return '4 · moderate'; if(k<17) return '5–6 · fresh'; if(k<25) return '7–8 · strong';
  if(k<34) return '9 · strong gale'; if(k<42) return '10 · storm'; return '11 · tempest';
}
function seaWord(k){ return k<4?'smooth':k<10?'moderate':k<19?'rough':k<30?'very rough':'huge high'; }
function windEff(){ return clamp(windBase+squall*0.42,0,1.2); }

function syncUI(){
  el('btnUI').classList.toggle('on',!document.body.classList.contains('hud-off'));
  el('btnLamp').classList.toggle('on',lampMode!=='auto');
  el('lampTxt').textContent='Lanterns '+lampMode;
  el('btnSquall').classList.toggle('on',squallTarget>0.5);
  el('btnSail').classList.toggle('on',sailMesh.visible);
  el('sailTxt').textContent=sailMesh.visible?'Sails set':'Sails furled';
  el('castTxt').textContent=shipState.underway?'Come to anchor':'Cast off';
  el('shipDot').classList.toggle('green',shipState.underway);
}
timeR.addEventListener('input',()=>{ dayT=+timeR.value; applyDay(); tickClock(); });
windR.addEventListener('input',()=>{ windBase=+windR.value; tickClock(); });

function toggleCast(){
  shipState.underway=!shipState.underway;
  if(!shipState.underway){ shipState.homing=true; }
  else { shipState.homing=false; shipState.speed=0; }
  wakeMesh.visible=shipState.underway;
  anchorLine.visible=!shipState.underway;
  syncUI();
}
function cycleLamp(){ lampMode = lampMode==='auto'?'on':lampMode==='on'?'off':'auto'; applyDay(); syncUI(); }
function toggleSquall(){ squallTarget=squallTarget>0.5?0:1; syncUI(); }
function toggleSails(){ const v=!sailMesh.visible; sailMesh.visible=v; furlMesh.visible=!v; syncUI(); }

el('btnCast').addEventListener('click',toggleCast);
el('btnLamp').addEventListener('click',cycleLamp);
el('btnSquall').addEventListener('click',toggleSquall);
el('btnSail').addEventListener('click',toggleSails);
el('btnUI').addEventListener('click',()=>{document.body.classList.toggle('hud-off');syncUI();});
document.querySelectorAll('.chip').forEach(c=>c.addEventListener('click',()=>setView(c.dataset.v)));

el('voxVal').textContent=VOXELS.toLocaleString();
el('voxCount').textContent=VOXELS.toLocaleString();
anchorLine.visible=true;

/* ============================================================
   animation
   ============================================================ */
let time=0, last=performance.now(), fpsAcc=0, fpsN=0, fps=60, hudT=0, shadowT=0, quality=1;
const dummy=new THREE.Object3D();
const tmpC=new THREE.Color();
const seaBase=new THREE.Color(PAL.sea), seaDeep=new THREE.Color(PAL.seaDeep), foamC=new THREE.Color(PAL.foam);
let tide=0;

function tickClock(){
  const s=sampleDay(dayT);
  const txt=fmtHour(s.hour);
  setVal(el('theHour'),txt); setVal(el('tlab'),txt);
  setVal(el('thePhase'),(squall>0.5?'Squall · ':'')+s.name);
}

function frame(now){
  const dt=Math.min(0.05,(now-last)/1000); last=now;
  time+=dt*(reduce?0.45:1);
  idle+=dt;
  squall=lerp(squall,squallTarget,1-Math.exp(-dt*1.4));
  tide=Math.sin(time*0.055)*0.42;

  if(!dragging && idle>6 && autoDrift) orbit.theta+=dt*0.032;

  /* camera smoothing */
  const k=1-Math.exp(-dt*7);
  cur.theta+=(orbit.theta-cur.theta)*k;
  cur.phi+=(orbit.phi-cur.phi)*k;
  cur.r+=(orbit.r-cur.r)*k;
  cur.tx+=(orbit.tx-cur.tx)*k; cur.ty+=(orbit.ty-cur.ty)*k; cur.tz+=(orbit.tz-cur.tz)*k;
  const sp=Math.sin(cur.phi);
  camera.position.set(cur.tx+cur.r*sp*Math.sin(cur.theta), cur.ty+cur.r*Math.cos(cur.phi), cur.tz+cur.r*sp*Math.cos(cur.theta));
  camera.lookAt(cur.tx,cur.ty,cur.tz);

  /* water */
  const amp=0.24+windEff()*0.8;
  const chop=squall*0.5;
  const sx=shipG.position.x, sz=shipG.position.z;
  const wcol=WM.instanceColor.array;
  for(let i=0;i<wc.length;i++){
    const c=wc[i];
    let h=Math.sin(c.x*0.30+time*1.2+c.ph)*0.5
         +Math.sin(c.z*0.22-time*1.02+c.ph*0.5)*0.44
         +Math.sin((c.x*0.55+c.z*0.9)*0.42+time*2.05)*0.3;
    if(chop) h+=(hash2(c.x*1.7,(c.z+((time*4)|0))*2.3)-0.5)*chop*2;
    h*=amp;
    const ddx=c.x-sx, ddz=c.z-sz; const d2=ddx*ddx+ddz*ddz;
    if(d2<289) h-=(1-Math.sqrt(d2)/17)*(shipState.underway?1.15:0.8);
    const y=tide+h;
    dummy.position.set(c.x,y,c.z); dummy.scale.set(1,1,1); dummy.rotation.set(0,0,0);
    dummy.updateMatrix(); WM.setMatrixAt(i,dummy.matrix);
    tmpC.copy(seaDeep).lerp(seaBase,clamp(c.shade*1.2,0,1));
    const crest=clamp((h-amp*0.42)*0.85,0,1);
    tmpC.lerp(foamC,crest*0.5);
    if(c.shore>=2) tmpC.lerp(foamC,0.28+Math.abs(Math.sin(time*1.7+c.ph))*0.3);
    const j=i*3; wcol[j]=tmpC.r; wcol[j+1]=tmpC.g; wcol[j+2]=tmpC.b;
  }
  WM.instanceMatrix.needsUpdate=true; WM.instanceColor.needsUpdate=true;

  for(let i=0;i<foamArr.length;i++){
    const f=foamArr[i];
    const s=0.25+Math.max(0,Math.sin(time*2.1+f.ph))*0.75;
    dummy.position.set(f.x,tide+0.5+Math.sin(time*1.3+f.ph)*0.14,f.z);
    dummy.scale.set(1,s,1); dummy.rotation.set(0,0,0); dummy.updateMatrix();
    foamMesh.setMatrixAt(i,dummy.matrix);
  }
  foamMesh.instanceMatrix.needsUpdate=true;

  /* ship */
  if(shipState.underway){
    const want=3.4+windEff()*7.4;
    shipState.speed=lerp(shipState.speed,want,1-Math.exp(-dt*0.5));
    if(shipState.homing){
      shipState.speed=lerp(shipState.speed,0,1-Math.exp(-dt*0.35));
      shipState.s=(shipState.s+shipState.speed*dt)%routeLen;
      const p=route.getPointAt(shipState.s/routeLen);
      if(shipState.speed<0.6 && p.distanceTo(new THREE.Vector3(shipState.anchored.x,0,shipState.anchored.z))<6){
        shipState.underway=false; shipState.homing=false; shipState.speed=0;
        shipG.position.copy(shipState.anchored); shipState.yaw=shipState.targetYaw;
        wakeMesh.visible=false; anchorLine.visible=true; syncUI();
      }
    }else{
      shipState.s=(shipState.s+shipState.speed*dt)%routeLen;
    }
    const u=shipState.s/routeLen;
    const p=route.getPointAt(u), tg=route.getTangentAt(u);
    shipG.position.x=p.x; shipG.position.z=p.z;
    shipState.yaw=Math.atan2(tg.x,tg.z);
  }else{
    shipG.position.x=lerp(shipG.position.x,shipState.anchored.x,1-Math.exp(-dt*1.2));
    shipG.position.z=lerp(shipG.position.z,shipState.anchored.z,1-Math.exp(-dt*1.2));
    shipState.yaw=lerp(shipState.yaw,shipState.targetYaw,1-Math.exp(-dt*1.2));
  }
  const roll=Math.sin(time*0.62)*0.028+windEff()*0.05*(shipState.underway?1.4:0.55);
  shipG.rotation.z=roll;
  shipG.rotation.y=shipState.yaw;
  shipG.rotation.x=Math.sin(time*0.5+1.2)*0.018+(shipState.underway?0.02:0);
  shipG.position.y=3.4+tide*0.55+Math.sin(time*0.85)*0.12;
  sailMesh.scale.z=1+Math.sin(time*1.1)*0.14*(0.4+windEff());
  furlMesh.scale.z=1+Math.sin(time*1.1)*0.06;

  /* flag */
  for(let i=0;i<flagArr.length;i++){
    const f=flagArr[i];
    const w=Math.sin(time*6.2+f.x*0.95+f.y*0.3)*(0.14+windEff()*0.42)*(f.x/7);
    dummy.position.set(f.x*0.92,f.y*0.7+w,Math.sin(time*4.2+f.x*0.6)*0.2);
    dummy.scale.set(1,1,1); dummy.rotation.set(0,0,w*0.5); dummy.updateMatrix();
    flagMesh.setMatrixAt(i,dummy.matrix);
  }
  flagMesh.instanceMatrix.needsUpdate=true;

  /* anchor line */
  if(anchorLine.visible){
    const bow=new THREE.Vector3(0,3.4,20).applyEuler(shipG.rotation).add(shipG.position);
    const pos=anchorLine.geometry.attributes.position.array;
    pos[0]=bow.x; pos[1]=bow.y-1.2; pos[2]=bow.z;
    pos[3]=2; pos[4]=tide+0.2; pos[5]=26;
    anchorLine.geometry.attributes.position.needsUpdate=true;
  }

  /* wake */
  if(wakeMesh.visible){
    const dirx=Math.sin(shipState.yaw), dirz=Math.cos(shipState.yaw);
    for(let i=0;i<wakeArr.length;i++){
      const t2=wakeArr[i].t, d=t2*26;
      const spread=Math.sin(t2*3.1)*2.4*(0.4+windEff());
      dummy.position.set(shipG.position.x-dirx*d+dirz*spread, tide+0.34+Math.sin(time*3+i)*0.1, shipG.position.z-dirz*d-dirx*spread);
      const s=1.1+t2*1.6;
      dummy.scale.set(s,0.3+t2*0.2,s); dummy.rotation.set(0,shipState.yaw,0); dummy.updateMatrix();
      wakeMesh.setMatrixAt(i,dummy.matrix);
    }
    wakeMesh.instanceMatrix.needsUpdate=true;
  }

  /* buoy bob */
  buoyG.children.forEach((b,i)=>{ b.position.y=tide+Math.sin(time*1.4+i)*0.16; b.rotation.z=Math.sin(time*1.1+i)*0.12; });
  boatsG.children.forEach((b,i)=>{ b.position.y=0.1+tide*0.8+Math.sin(time*1.2+i*1.7)*0.1; b.rotation.z=Math.sin(time*0.9+i)*0.06; });

  /* crane pendulum */
  craneG.userData.arm.rotation.z=Math.sin(time*0.7)*0.16*(0.4+windEff());

  /* windmill */
  millG.userData.blade.rotation.z=time*(0.35+windEff()*1.9);

  /* clock hands */
  const hs=sampleDay(dayT);
  const hAng=-((hs.hour%12)/12)*Math.PI*2, mAng=-((hs.hour%1)*60/60)*Math.PI*2;
  const hands=[hAng,mAng];
  for(let i=0;i<2;i++){
    const a=clockMesh.arr[i];
    dummy.position.set(a.x,a.y,a.z);
    dummy.scale.set(a.sx,a.sy,0.22);
    dummy.rotation.set(0,0,hands[i]); dummy.updateMatrix();
    clockMesh.mesh.setMatrixAt(i,dummy.matrix);
  }
  clockMesh.mesh.instanceMatrix.needsUpdate=true;

  /* clouds */
  cloudsG.position.x+=dt*(1.4+windEff()*5.5);
  if(cloudsG.position.x>90) cloudsG.position.x-=180;

  /* gulls */
  for(const g of gulls){
    const u=g.userData, a=time*u.sp+u.ph;
    g.position.set(u.cx+Math.cos(a)*u.r, u.y+Math.sin(a*1.7)*1.8, u.cz+Math.sin(a)*u.r);
    g.rotation.y=a+Math.PI/2;
    const fl=Math.sin(time*6+u.ph)*0.7;
    u.wl.rotation.z=-fl; u.wr.rotation.z=fl;
  }

  /* walkers */
  for(const w of walkers){ w.f.rotation.y=Math.sin(time*0.4+w.ph)*0.9; w.f.position.y=QT+0.6+Math.abs(Math.sin(time*2+w.ph))*0.08; }
  const st=(time*0.35)%1;
  stroll.position.x=lerp(-20,26,(1-Math.cos(st*Math.PI*2))/2);
  stroll.rotation.y=Math.cos(st*Math.PI*2)>0?Math.PI/2:-Math.PI/2;
  const lp=Math.sin(time*6)*0.5;
  stroll.userData.legs[0].rotation.x=lp; stroll.userData.legs[1].rotation.x=-lp;
  deckFolk.forEach((f,i)=>{ f.rotation.y=Math.sin(time*0.5+i)*0.8; f.rotation.z=Math.sin(time*0.62+i*1.3)*0.06; });

  /* tender shuttle */
  const per=26, ph=(time%per)/per;
  const t1=ph<0.3?0 : ph<0.55?(ph-0.3)/0.25 : ph<0.8?1 : ph<0.95?1-(ph-0.8)/0.15 : 0;
  const ease=t1<0.5?2*t1*t1:1-Math.pow(-2*t1+2,2)/2;
  tenderG.position.set(lerp(5,4.6,ease),tide+Math.sin(time*1.6)*0.12,lerp(-3,7,ease));
  tenderG.rotation.y=lerp(-0.5,-1.2,ease)+Math.sin(time*0.9)*0.05;

  /* chimney smoke */
  puffTimer-=dt;
  if(puffTimer<=0){
    puffTimer=0.42;
    const c=chimneys[puffIdx%chimneys.length]; puffIdx++;
    for(const p of puffs){ if(!p.live){ p.live=true; p.x=c[0]+(Math.random()-0.5)*0.4; p.y=c[1]; p.z=c[2]+(Math.random()-0.5)*0.4; p.age=0; p.life=2.6+Math.random()*1.6; break; } }
  }
  const drift=(0.5+windEff()*3.2)*dt;
  for(let i=0;i<puffs.length;i++){
    const p=puffs[i];
    if(!p.live){ dummy.scale.set(0,0,0); dummy.position.set(0,-50,0); dummy.rotation.set(0,0,0); dummy.updateMatrix(); smokeMesh.setMatrixAt(i,dummy.matrix); continue; }
    p.age+=dt;
    if(p.age>p.life){ p.live=false; dummy.scale.set(0,0,0); dummy.position.set(0,-50,0); dummy.updateMatrix(); smokeMesh.setMatrixAt(i,dummy.matrix); continue; }
    const u=p.age/p.life;
    dummy.position.set(p.x+drift*p.age*2.2,p.y+p.age*1.35+Math.sin(p.age*2)*0.2,p.z+Math.sin(p.age*1.6)*0.4);
    const s=0.5+u*2.3;
    dummy.scale.set(s,s,s); dummy.rotation.set(p.age,p.age*0.7,0); dummy.updateMatrix();
    smokeMesh.setMatrixAt(i,dummy.matrix);
    tmpC.copy(M.smoke.color).lerp(scene.fog.color,u*0.9);
    smokeMesh.setColorAt(i,tmpC);
  }
  smokeMesh.instanceMatrix.needsUpdate=true; if(smokeMesh.instanceColor) smokeMesh.instanceColor.needsUpdate=true;

  /* rain */
  if(squall>0.02){
    rainMesh.visible=true;
    for(let i=0;i<drops.length;i++){
      const d=drops[i];
      d.y-=(46+windEff()*40)*dt; d.x+=windEff()*16*dt;
      if(d.y< -1){ d.y=64+Math.random()*10; d.x=cur.tx+(Math.random()-0.5)*150; d.z=cur.tz+(Math.random()-0.5)*150; }
      dummy.position.set(d.x,d.y,d.z); dummy.scale.set(1,1+windEff()*0.8,1);
      dummy.rotation.set(0,0,-windEff()*0.35); dummy.updateMatrix();
      rainMesh.setMatrixAt(i,dummy.matrix);
    }
    rainMesh.instanceMatrix.needsUpdate=true;
    M.rain.opacity=0.2+squall*0.35;
  }else rainMesh.visible=false;

  /* beam rotation */
  if(beamGroup.visible) beamGroup.rotation.y+=dt*(0.55+windEff()*0.25);

  /* shadow refresh */
  shadowT-=dt;
  if(shadowT<=0){ shadowT=0.22; renderer.shadowMap.needsUpdate=true; }

  renderer.render(scene,camera);

  /* fps + adaptive quality */
  fpsAcc+=dt; fpsN++;
  if(fpsAcc>0.5){ fps=fpsN/fpsAcc; fpsAcc=0; fpsN=0;
    if(fps<30&&quality===1){ quality=0; renderer.shadowMap.enabled=false; sun.castShadow=false; renderer.shadowMap.needsUpdate=true; }
    else if(fps>48&&quality===0&&false){ quality=1; renderer.shadowMap.enabled=true; }
  }

  /* HUD throttle */
  hudT-=dt;
  if(hudT<=0){
    hudT=0.25;
    const s=sampleDay(dayT);
    const kn=knots();
    setVal(el('windVal'),Math.round(kn)+' kn');
    el('windBar').style.width=clamp(kn/52*100,3,100)+'%';
    setVal(el('beaufort'),beaufort(kn));
    setVal(el('seaState'),seaWord(kn));
    const th=(tide+0.4)/0.84;
    el('tideBar').style.height=clamp(th*100,4,100)+'%';
    setVal(el('tideVal'),(tide>0?'+':'')+tide.toFixed(1).replace('-','−')+' m');
    const bx=camera.position.x-cur.tx, bz=camera.position.z-cur.tz;
    const bearing=(Math.atan2(-bx,-bz)*180/Math.PI+360)%360;
    setVal(el('theBearing'),Math.round(bearing)+'°');
    el('needle').setAttribute('transform','rotate('+bearing.toFixed(1)+' 32 32)');
    setVal(el('shipStatus'),shipState.underway?(shipState.homing?'coming in':'under way'):'at anchor');
    setVal(el('lampVal'),lampF>0.05?'alight':'extinguished');
    el('lampDot').classList.toggle('on',lampF>0.05);
    setVal(el('fpsVal'),Math.round(fps)+' fps · '+(quality?'full':'lean'));
    setVal(el('theHour'),fmtHour(s.hour)); setVal(el('tlab'),fmtHour(s.hour));
    setVal(el('thePhase'),(squall>0.5?'Squall · ':'')+s.name);
    setVal(el('wlab'),Math.round(kn)+' kn');
  }
  requestAnimationFrame(frame);
}

addEventListener('resize',()=>{
  camera.aspect=innerWidth/innerHeight; camera.updateProjectionMatrix();
  renderer.setSize(innerWidth,innerHeight);
});

/* ============================================================
   go
   ============================================================ */
applyDay(); tickClock(); syncUI();
renderer.shadowMap.needsUpdate=true;
renderer.render(scene,camera);
requestAnimationFrame(frame);
window.__ok=true;
setTimeout(()=>document.getElementById('boot').classList.add('gone'),420);
</script>
</body>
</html>
```

**What's in the bay:** a quay with seawall, bollards, bonded warehouse, chandlery, customs house, a clock tower whose hands follow the time slider, three tiers of cottages climbing to a church tower and a windmill whose sails turn with the wind; a rubble breakwater with a banded lighthouse casting a rotating beam after dusk, an east pier with a red beacon, a swinging derrick crane, fish-market stalls, barrels, a cart, a slipway with a half-built hull, four moored fishing boats, a rowing tender shuttling out to the ship, strolling figures, seven wheeling gulls, drifting voxel clouds, chimney smoke, foam that flickers along every shoreline, and the three-masted barque *Meridian* — cream canvas, yellow strake, lit stern windows, ensign fluttering.

**Controls:** drag to orbit, scroll to zoom, right-drag/shift-drag to pan, wheel over a panel still works. Sliders scrub the day cycle (dawn → night, with lamp-lighting, sky gradient, sea tint and star field) and the wind (wave height, sail belly, cloud speed, mill, flag, rain slant). `SPACE` casts the ship off to cruise the sound and home back to its mooring, `F` sets/fururs canvas, `L` cycles lanterns, `S` brings in a rain squall, `H` hides the instruments, `1–5` jump to camera stations, `R` toggles the idle drift.