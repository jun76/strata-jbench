# Calling at the Harbour — a voxel chart

A single-file Three.js scene (r128 from cdnjs, no module imports): a stone quay, a town climbing a hill, a turning lighthouse, a windmill, and the barque *Meridian* riding the last of the ebb. Everything is built from cubes with baked per-face ambient occlusion, the sea is an instanced voxel grid with wave quantisation and shoreline foam, and the tide actually rises and falls under the ship. Hover and click objects to write them into the watch log; drag to walk the wall.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1" />
<title>Calling at the Harbour — Voxel Sheet VII</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bodoni+Moda:ital,opsz,wght@0,6..96,400;0,6..96,700;0,6..96,900;1,6..96,400;1,6..96,600&family=IBM+Plex+Mono:wght@300;400;500;600&display=swap" rel="stylesheet">
<style>
:root{
  --ink:#07161f; --ink2:#0b202c;
  --cream:#f4ead6; --dim:rgba(244,234,214,.62); --faint:rgba(244,234,214,.34);
  --ochre:#e6a94f; --port:#d5493c; --sea:#5e9db5;
  --hair:rgba(244,234,214,.16);
}
*{box-sizing:border-box}
html,body{margin:0;height:100%;overflow:hidden;background:var(--ink);
  font-family:"IBM Plex Mono",ui-monospace,Menlo,monospace;color:var(--cream)}
canvas#c{position:fixed;inset:0;width:100%;height:100%;display:block;cursor:grab}
canvas#c.pick{cursor:crosshair}
canvas#c:active{cursor:grabbing}

/* ---- ambient layers ---- */
.grain{position:fixed;inset:0;z-index:3;pointer-events:none;opacity:.055;mix-blend-mode:overlay;
  background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='220' height='220'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='3'/></filter><rect width='220' height='220' filter='url(%23n)'/></svg>")}
.vig{position:fixed;inset:0;z-index:2;pointer-events:none;
  background:radial-gradient(120% 90% at 50% 42%, transparent 40%, rgba(4,12,18,.55) 100%)}
.frame{position:fixed;inset:18px;z-index:4;pointer-events:none}
.tick{position:absolute;width:13px;height:13px}
.tick::before,.tick::after{content:'';position:absolute;background:var(--faint)}
.tick::before{left:50%;top:0;width:1px;height:100%}
.tick::after{top:50%;left:0;height:1px;width:100%}
.tick.a{left:0;top:0}.tick.b{right:0;top:0}.tick.c{left:0;bottom:0}.tick.d{right:0;bottom:0}

/* ---- ui ---- */
#ui{position:fixed;inset:0;z-index:6;pointer-events:none;transition:opacity .5s ease}
#ui.hide{opacity:0}
.panel{background:rgba(7,22,31,.60);border:1px solid var(--hair);
  -webkit-backdrop-filter:blur(7px);backdrop-filter:blur(7px);
  box-shadow:0 18px 40px rgba(2,8,14,.45), inset 0 1px 0 rgba(244,234,214,.07);
  padding:13px 15px;pointer-events:auto}
.phead{display:flex;justify-content:space-between;align-items:baseline;gap:10px;
  font-size:10px;letter-spacing:.26em;text-transform:uppercase;color:var(--dim);
  border-bottom:1px solid var(--hair);padding-bottom:7px;margin-bottom:9px}
.phead b{font-family:"Bodoni Moda",serif;font-weight:700;font-size:15px;letter-spacing:.02em;color:var(--ochre)}

.masthead{position:absolute;left:30px;top:26px;max-width:min(48ch,46vw);pointer-events:none}
.kicker{font-size:10px;letter-spacing:.3em;text-transform:uppercase;color:var(--dim);display:flex;align-items:center;gap:9px}
.kicker i{width:7px;height:7px;background:var(--port);display:inline-block;box-shadow:0 0 10px rgba(213,73,60,.8)}
h1{margin:6px 0 0;font-weight:400}
h1 .pre{font-family:"Bodoni Moda",serif;font-style:italic;font-size:clamp(15px,1.8vw,25px);color:var(--ochre);display:block}
h1 .big{font-family:"Bodoni Moda",serif;font-weight:900;font-size:clamp(44px,7.4vw,112px);
  line-height:.84;letter-spacing:-.038em;display:block;margin:.02em 0 .14em;
  text-shadow:0 10px 40px rgba(0,0,0,.5)}
.lede{font-size:11.5px;line-height:1.75;color:var(--dim);max-width:44ch;font-weight:300}
.lede em{font-family:"Bodoni Moda",serif;font-style:italic;color:var(--cream)}

.rail{position:absolute;right:26px;top:26px;width:216px;display:flex;flex-direction:column;gap:11px}
.rail button{appearance:none;background:transparent;border:0;border-left:2px solid rgba(244,234,214,.2);
  color:rgba(244,234,214,.72);font:inherit;font-size:10.5px;letter-spacing:.17em;text-transform:uppercase;
  padding:7px 11px;text-align:left;cursor:pointer;transition:all .25s cubic-bezier(.2,.8,.2,1);width:100%}
.rail button:hover{color:var(--cream);border-left-color:var(--ochre);transform:translateX(5px);background:rgba(230,169,79,.10)}
.rail button.on{color:var(--cream);border-left-color:var(--ochre);background:linear-gradient(90deg,rgba(230,169,79,.18),transparent 70%)}
.rail button.on::after{content:' ●';color:var(--ochre)}
.hour{font-family:"Bodoni Moda",serif;font-weight:700;font-size:38px;line-height:1;font-variant-numeric:tabular-nums;letter-spacing:-.01em}
.phase{font-size:10px;letter-spacing:.22em;text-transform:uppercase;color:var(--dim);margin-top:4px}
.chips{display:flex;gap:6px;margin-top:9px;flex-wrap:wrap}
.chips button{border:1px solid var(--hair);border-left-width:1px;padding:5px 8px;font-size:9.5px;letter-spacing:.14em}
.chips button:hover{transform:none;background:rgba(230,169,79,.14)}
input[type=range]{width:100%;-webkit-appearance:none;appearance:none;background:transparent;margin:12px 0 2px;cursor:pointer}
input[type=range]::-webkit-slider-runnable-track{height:2px;background:rgba(244,234,214,.22)}
input[type=range]::-moz-range-track{height:2px;background:rgba(244,234,214,.22)}
input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:11px;height:11px;margin-top:-4.5px;
  background:var(--port);border:1px solid var(--cream);box-shadow:0 0 14px rgba(213,73,60,.55)}
input[type=range]::-moz-range-thumb{width:11px;height:11px;background:var(--port);border:1px solid var(--cream)}

.log{position:absolute;left:30px;bottom:26px;width:min(360px,42vw)}
#logList{list-style:none;margin:0;padding:0;font-size:11.5px}
#logList li{display:flex;gap:9px;align-items:baseline;padding:5px 0;border-bottom:1px dashed rgba(244,234,214,.13);
  opacity:0;transform:translateY(7px);animation:rowIn .55s cubic-bezier(.2,.8,.2,1) forwards}
#logList li:last-child{border-bottom:0}
#logList .t{color:var(--ochre);flex:0 0 42px;font-variant-numeric:tabular-nums}
#logList .e{flex:1 1 auto;color:rgba(244,234,214,.9)}
#logList .p{flex:0 0 auto;font-size:9.5px;letter-spacing:.16em;text-transform:uppercase;color:var(--faint)}
#logList li.fresh .e{color:var(--port)}
.gauges{display:flex;gap:16px;align-items:center;margin-top:11px;padding-top:10px;border-top:1px solid var(--hair)}
.gauge{display:flex;flex-direction:column;gap:5px;font-size:9.5px;letter-spacing:.2em;text-transform:uppercase;color:var(--faint)}
.bar{width:96px;height:4px;background:rgba(244,234,214,.14);position:relative;overflow:hidden}
.bar i{position:absolute;left:0;top:0;bottom:0;background:linear-gradient(90deg,var(--sea),var(--ochre));transition:width .5s ease}
.gauge span{font-variant-numeric:tabular-nums;color:var(--cream);letter-spacing:.08em;font-size:11px}
.rose{width:38px;height:38px}
.rose circle{fill:none;stroke:rgba(244,234,214,.22);stroke-width:1}
.rose .tk{stroke:rgba(244,234,214,.3);stroke-width:1}
.rose path{fill:var(--port)}

.hud{position:absolute;right:26px;bottom:26px;text-align:right;font-size:10px;letter-spacing:.16em;
  text-transform:uppercase;color:var(--faint);pointer-events:none;line-height:2}
.hud b{font-family:"Bodoni Moda",serif;font-weight:700;font-size:14px;letter-spacing:.02em;color:var(--cream);font-variant-numeric:tabular-nums}
.hint{position:absolute;left:50%;bottom:16px;transform:translateX(-50%);font-size:9.5px;letter-spacing:.22em;
  text-transform:uppercase;color:rgba(244,234,214,.42);pointer-events:none;white-space:nowrap}
#tip{position:absolute;left:0;top:0;transform:translate(-50%,-118%);pointer-events:none;opacity:0;
  transition:opacity .22s ease, transform .22s ease;font-size:10px;letter-spacing:.14em;text-transform:uppercase;
  background:rgba(7,22,31,.82);border:1px solid var(--hair);padding:8px 11px;white-space:nowrap;
  box-shadow:0 10px 26px rgba(2,8,14,.5)}
#tip.on{opacity:1;transform:translate(-50%,-128%)}
#tip b{display:block;font-family:"Bodoni Moda",serif;font-weight:700;font-size:15px;letter-spacing:.01em;color:var(--cream);text-transform:none}
#tip s{display:block;text-decoration:none;color:var(--ochre);margin-top:3px;font-size:9.5px}
#tip::after{content:'';position:absolute;left:50%;bottom:-5px;width:8px;height:8px;margin-left:-4px;
  background:rgba(7,22,31,.82);border-right:1px solid var(--hair);border-bottom:1px solid var(--hair);transform:rotate(45deg)}

#load{position:fixed;inset:0;z-index:20;display:flex;flex-direction:column;align-items:center;justify-content:center;
  gap:16px;background:var(--ink);transition:opacity .9s ease}
#load.gone{opacity:0;pointer-events:none}
#load .t1{font-family:"Bodoni Moda",serif;font-style:italic;font-size:19px;color:var(--ochre)}
#load .t2{font-family:"Bodoni Moda",serif;font-weight:900;font-size:clamp(40px,8vw,90px);letter-spacing:-.04em;line-height:.85}
#load .bar{width:190px;height:2px;background:rgba(244,234,214,.16);overflow:hidden}
#load .bar i{display:block;height:100%;width:30%;background:var(--port);animation:sweep 1.15s cubic-bezier(.6,.1,.4,.9) infinite}
#load .msg{font-size:10px;letter-spacing:.3em;text-transform:uppercase;color:var(--dim)}
@keyframes sweep{0%{transform:translateX(-110%)}100%{transform:translateX(360%)}}
@keyframes rowIn{to{opacity:1;transform:none}}

@media (max-width:900px){
  .masthead{left:18px;top:16px;max-width:70vw}
  .rail{right:14px;top:auto;bottom:14px;width:170px;gap:8px}
  .log{left:14px;bottom:14px;width:44vw;display:none}
  .hud{display:none}
  .hint{font-size:9px;bottom:10px}
}
@media (prefers-reduced-motion:reduce){.bar i,#load .bar i{animation:none}}
</style>
</head>
<body>
<canvas id="c"></canvas>
<div class="vig"></div>
<div class="grain"></div>
<div class="frame"><i class="tick a"></i><i class="tick b"></i><i class="tick c"></i><i class="tick d"></i></div>

<div id="ui">
  <header class="masthead">
    <div class="kicker"><i></i>Sounding VII · 41°22′N 8°14′W · 1 cube = ¼ fathom</div>
    <h1><span class="pre">Calling at the</span><span class="big">Harbour</span></h1>
    <p class="lede">The barque <em>Meridian</em> rides the last of the ebb off the old quay, courses clewed up,
      the town light just turned. Two boats are going off with the pilot and the bills of lading.
      Drag to walk the wall; click a thing to enter it in the log.</p>
  </header>

  <nav class="rail">
    <div class="panel">
      <div class="phead"><span>Vantage</span><b id="viewName">Roadstead</b></div>
      <button data-view="roadstead" class="on">Roadstead</button>
      <button data-view="quay">Quay steps</button>
      <button data-view="light">Point light</button>
      <button data-view="mast">Masthead</button>
      <button data-view="wall">Breakwater</button>
      <button data-view="admiralty">Admiralty view</button>
    </div>
    <div class="panel">
      <div class="phead"><span>Rig &amp; weather</span></div>
      <button data-toggle="sails" class="on">Sails set</button>
      <button data-toggle="drift" class="on">Time drifts</button>
      <button data-toggle="mist">Sea mist</button>
      <button data-toggle="lanterns" class="on">Lanterns</button>
    </div>
    <div class="panel">
      <div class="phead"><span>Hour</span></div>
      <div class="hour" id="hourBig">06:36</div>
      <div class="phase" id="phase">Morning tide making</div>
      <input type="range" id="hour" min="0" max="24" step="0.02" value="6.6">
      <div class="chips">
        <button data-hour="5.3">Dawn</button><button data-hour="12.2">Noon</button>
        <button data-hour="18.4">Golden</button><button data-hour="22">Watch</button>
      </div>
    </div>
  </nav>

  <aside class="log panel">
    <div class="phead"><span>Watch log</span><b id="clock">06:36</b></div>
    <ul id="logList"></ul>
    <div class="gauges">
      <div class="gauge"><label>Tide</label><div class="bar"><i id="tideBar" style="width:50%"></i></div><span id="tideVal">+0.00</span></div>
      <div class="gauge"><label>Wind</label>
        <svg class="rose" viewBox="0 0 40 40">
          <circle cx="20" cy="20" r="14"/>
          <line class="tk" x1="20" y1="3" x2="20" y2="7"/><line class="tk" x1="20" y1="33" x2="20" y2="37"/>
          <line class="tk" x1="3" y1="20" x2="7" y2="20"/><line class="tk" x1="33" y1="20" x2="37" y2="20"/>
          <g id="roseArrow"><path d="M20 7 L24 17 L20 14.6 L16 17 Z"/><line class="tk" x1="20" y1="16" x2="20" y2="31"/></g>
        </svg>
        <span id="windVal">SSW 9 kt</span>
      </div>
    </div>
  </aside>

  <div class="hud">
    <div>voxels <b id="hVox">—</b> · faces <b id="hFac">—</b> · draws <b id="hDraw">—</b></div>
    <div>bearing <b id="hBear">—</b> · range <b id="hRan">—</b></div>
    <div>vessels in call <b>3</b></div>
  </div>

  <div class="hint">drag orbit · wheel zoom · shift/right-drag pan · click an object · press H to hide panels</div>
  <div id="tip"><b></b><s></s></div>
</div>

<div id="load">
  <div class="t1"> sounding the channel —</div>
  <div class="t2">Harbour</div>
  <div class="bar"><i></i></div>
  <div class="msg" id="loadMsg">quarrying the cubes</div>
</div>

<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
(function(){
if(!window.THREE){document.getElementById('loadMsg').textContent='three.js failed to load — check your connection';return;}

/* ============ helpers ============ */
const clamp=(v,a,b)=>v<a?a:(v>b?b:v);
const lerp=(a,b,t)=>a+(b-a)*t;
function hash3(x,y,z){let n=(Math.floor(x)*374761393+Math.floor(y)*668265263+Math.floor(z)*1442695041)|0;
  n=(n^(n>>>13))|0;n=Math.imul(n,1274126177);n=(n^(n>>>16))|0;return (n>>>0)/4294967296;}
function rng(seed){let s=(seed|0)||12345;return function(){s=(Math.imul(s,1664525)+1013904223)|0;return (s>>>0)/4294967296;};}
function shade(c,f){let r=clamp(((c>>16)&255)*f,0,255)|0,g=clamp(((c>>8)&255)*f,0,255)|0,b=clamp((c&255)*f,0,255)|0;return (r<<16)|(g<<8)|b;}
function lhex(a,b,t){const r=Math.round(lerp((a>>16)&255,(b>>16)&255,t)),g=Math.round(lerp((a>>8)&255,(b>>8)&255,t)),bb=Math.round(lerp(a&255,b&255,t));return (r<<16)|(g<<8)|bb;}
const V3=THREE.Vector3, C3=THREE.Color;

/* ============ voxel builder ============ */
const FACES=[
 {n:[ 1,0,0],t1:[0,1,0],t2:[0,0, 1],b:0.86},
 {n:[-1,0,0],t1:[0,1,0],t2:[0,0,-1],b:0.86},
 {n:[0, 1,0],t1:[0,0,1],t2:[ 1,0,0],b:1.00},
 {n:[0,-1,0],t1:[0,0,1],t2:[-1,0,0],b:0.55},
 {n:[0,0, 1],t1:[1,0,0],t2:[0, 1,0],b:0.92},
 {n:[0,0,-1],t1:[1,0,0],t2:[0,-1,0],b:0.78}
];
class VB{
  constructor(){this.occ=new Map();}
  key(x,y,z){return (x+1024)+(y+1024)*2048+(z+1024)*4194304;}
  set(x,y,z,c,m){x=Math.round(x);y=Math.round(y);z=Math.round(z);
    const j=1+(hash3(x,y,z)-0.5)*0.11;
    this.occ.set(this.key(x,y,z),(shade(c,j)<<1)|(m?1:0));}
  has(x,y,z){return this.occ.has(this.key(Math.round(x),Math.round(y),Math.round(z)));}
  del(x,y,z){this.occ.delete(this.key(Math.round(x),Math.round(y),Math.round(z)));}
  box(x0,x1,y0,y1,z0,z1,c,m){for(let x=x0;x<=x1;x++)for(let y=y0;y<=y1;y++)for(let z=z0;z<=z1;z++)this.set(x,y,z,c,m);}
  disc(cx,cz,y,r,c,m){const r2=r*r;
    for(let x=Math.floor(cx-r);x<=Math.ceil(cx+r);x++)for(let z=Math.floor(cz-r);z<=Math.ceil(cz+r);z++){
      const dx=x-cx,dz=z-cz;if(dx*dx+dz*dz<=r2)this.set(x,y,z,c,m);}}
  ell(cx,cz,rx,rz,cb){for(let x=Math.floor(cx-rx);x<=Math.ceil(cx+rx);x++)for(let z=Math.floor(cz-rz);z<=Math.ceil(cz+rz);z++){
      const dx=(x-cx)/rx,dz=(z-cz)/rz,d=Math.sqrt(dx*dx+dz*dz);
      const wob=1-(hash3(x,17,z)-0.4)*0.26; if(d<=wob)cb(x,z,d/wob);}}
  roof(x0,x1,z0,z1,y,c,rows){rows=rows||3;const hw=(x1-x0)/2;
    for(let i=0;i<=rows;i++){const sh=Math.round(hw*i/rows);this.box(x0+sh,x1-sh,y+i,y+i,z0-1,z1+1,c);}}
  pyramid(x0,x1,z0,z1,y,c){let i=0;while(x0+i<=x1-i&&z0+i<=z1-i){this.box(x0+i,x1-i,y+i,y+i,z0+i,z1-i,c);i++;}}
  surface(x,z){for(let y=60;y>=-1;y--)if(this.has(x,y,z))return y+1;return 0;}
  geometry(m){
    const pos=[],nor=[],col=[],idx=[];
    for(const [k,v] of this.occ){
      const c=v>>>1,mm=v&1;if(mm!==m)continue;
      const x=(k%2048)-1024,y=(Math.floor(k/2048)%2048)-1024,z=Math.floor(k/4194304)-1024;
      const cr=((c>>16)&255)/255,cg=((c>>8)&255)/255,cb=(c&255)/255;
      for(let f=0;f<6;f++){
        const fd=FACES[f],nx=x+fd.n[0],ny=y+fd.n[1],nz=z+fd.n[2];
        if(this.has(nx,ny,nz))continue;
        const t1=fd.t1,t2=fd.t2,base=pos.length/3;
        for(let s=0;s<4;s++){
          const s1=(s===0||s===3)?-1:1, s2=(s<2)?-1:1;
          let occ=0;
          if(this.has(nx+t1[0]*s1,ny+t1[1]*s1,nz+t1[2]*s1))occ++;
          if(this.has(nx+t2[0]*s2,ny+t2[1]*s2,nz+t2[2]*s2))occ++;
          if(this.has(nx+t1[0]*s1+t2[0]*s2,ny+t1[1]*s1+t2[1]*s2,nz+t1[2]*s1+t2[2]*s2))occ++;
          const sh=fd.b*(1-0.135*occ);
          pos.push(nx+t1[0]*s1*0.5+t2[0]*s2*0.5, ny+t1[1]*s1*0.5+t2[1]*s2*0.5, nz+t1[2]*s1*0.5+t2[2]*s2*0.5);
          nor.push(fd.n[0],fd.n[1],fd.n[2]);
          col.push(cr*sh,cg*sh,cb*sh);
        }
        idx.push(base,base+1,base+2,base,base+2,base+3);
      }
    }
    const g=new THREE.BufferGeometry();
    g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));
    g.setAttribute('normal',new THREE.Float32BufferAttribute(nor,3));
    g.setAttribute('color',new THREE.Float32BufferAttribute(col,3));
    g.setIndex(idx);g.computeBoundingSphere();
    return g;
  }
}

/* ============ palette ============ */
const PAL={
  wetrock:0x525c66, rock:0x6b7079, rockL:0x7d838c, stone:0x7c7669, stoneL:0x9a9482,
  cobble:0x837c6c, quarrel:0x8d8674, sand:0xc7b384, dirt:0x7d6a4b, grass:0x6e8d4c, grassD:0x5c7a41,
  plaster:0xd9c6a3, plasterW:0xece0c9, timber:0x6b4a32, timberD:0x4c3423,
  slate:0x4e5a63, tile:0xa2503f, iron:0x333c48, white:0xf2e9d6, port:0xbb3f33, ochre:0xc8963f,
  deck:0x8b6a45, hull:0x2c3b49, hullD:0x223040, sail:0xf1e6cc
};

/* ============ 3x5 voxel lettering ============ */
const GLY={
 'A':['111','101','111','101','101'],'B':['110','101','110','101','110'],'C':['111','100','100','100','111'],
 'D':['110','101','101','101','110'],'E':['111','100','110','100','111'],'F':['111','100','110','100','100'],
 'G':['111','100','101','101','111'],'H':['101','101','111','101','101'],'I':['111','010','010','010','111'],
 'J':['001','001','001','101','111'],'K':['101','101','010','101','101'],'L':['100','100','100','100','111'],
 'M':['101','111','111','101','101'],'N':['101','111','111','111','101'],'O':['111','101','101','101','111'],
 'P':['110','101','110','100','100'],'Q':['111','101','101','111','001'],'R':['110','101','110','101','101'],
 'S':['111','100','111','001','111'],'T':['111','010','010','010','010'],'U':['101','101','101','101','111'],
 'V':['101','101','101','101','010'],'W':['101','101','111','111','101'],'X':['101','101','010','101','101'],
 'Y':['101','101','010','010','010'],'Z':['111','001','010','100','111'],
 '0':['111','101','101','101','111'],'1':['010','110','010','010','111'],'2':['111','001','111','100','111'],
 '3':['111','001','111','001','111'],'4':['101','101','111','001','001'],'5':['111','100','111','001','111'],
 '6':['110','100','111','101','110'],'7':['111','001','010','010','010'],'8':['111','101','111','101','111'],
 '9':['111','101','111','001','110'],'-':['000','000','111','000','000'],'·':['000','010','000','000','000'],
 ' ':['000','000','000','000','000']};
function paintText(vb,cx,cy,cz,str,color,u,v,n,m){
  const L=str.toUpperCase().length,w=L*4-1;
  let px=cx-u[0]*((w-1)/2);
  for(const ch of str){const g=GLY[ch]||GLY[' '];
    for(let r=0;r<5;r++)for(let cc=0;cc<3;cc++) if(g[r][cc]==='1'){
      const off=px+cx*0;
      vb.set(px+u[0]*cc+v[0]*(4-r)+n[0], cy+v[1]*(4-r)+n[1], cz+u[2]*cc+v[2]*(4-r)+n[2], color, m);
    }
    px+=u[0]*4;
  }
}

/* ============ renderer / scene ============ */
const canvas=document.getElementById('c');
const renderer=new THREE.WebGLRenderer({canvas,antialias:true,powerPreference:'high-performance'});
renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,2));
renderer.setSize(innerWidth,innerHeight);
renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;

const scene=new THREE.Scene();
scene.fog=new THREE.FogExp2(0xa8c6d6,0.0042);
const camera=new THREE.PerspectiveCamera(42,innerWidth/innerHeight,0.6,4200);

/* sky */
const skyU={uTop:{value:new C3()},uHor:{value:new C3()},uSea:{value:new C3()},
  uSunDir:{value:new V3(0,1,0)},uSunCol:{value:new C3()},uNight:{value:0},uTime:{value:0}};
const sky=new THREE.Mesh(new THREE.SphereGeometry(1700,40,24),new THREE.ShaderMaterial({
  uniforms:skyU,side:THREE.BackSide,depthWrite:false,fog:false,
  vertexShader:`varying vec3 vD;void main(){vD=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);}`,
  fragmentShader:`precision highp float;varying vec3 vD;uniform vec3 uTop,uHor,uSea,uSunDir,uSunCol;uniform float uNight,uTime;
   float hsh(vec3 p){return fract(sin(dot(p,vec3(12.9898,78.233,37.719)))*43758.5453);}
   void main(){
     vec3 d=normalize(vD);
     vec3 col=mix(uHor,uTop,pow(max(d.y,0.0),0.55));
     col=mix(col,uSea,smoothstep(0.0,-0.10,d.y));
     float sd=max(dot(d,uSunDir),0.0);
     col+=uSunCol*pow(sd,230.0)*5.0;
     col+=uSunCol*pow(sd,7.0)*0.26*(1.0-uNight*0.55);
     float st=step(0.9973,hsh(floor(d*520.0)))*uNight*smoothstep(0.05,0.32,d.y);
     col+=vec3(st)*(0.55+0.45*sin(uTime*1.9+st*97.0));
     gl_FragColor=vec4(col+(hsh(vec3(gl_FragCoord.xy,uTime))-0.5)*0.006,1.0);
   }`
}));
sky.renderOrder=-1;scene.add(sky);

/* lights */
const sun=new THREE.DirectionalLight(0xffffff,1.15);
sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);
{const s=sun.shadow.camera;s.left=-150;s.right=150;s.top=150;s.bottom=-150;s.near=40;s.far=560;s.updateProjectionMatrix();}
sun.shadow.bias=-0.0009;sun.shadow.normalBias=0.055;
scene.add(sun);scene.add(sun.target);sun.target.position.set(0,0,0);
const hemi=new THREE.HemisphereLight(0xa8d4e6,0x35452f,0.55);scene.add(hemi);
const amb=new THREE.AmbientLight(0x24313f,0.32);scene.add(amb);

/* materials */
const matSolid=new THREE.MeshLambertMaterial({vertexColors:true});
const matEmis=new THREE.MeshBasicMaterial({vertexColors:true});
const matCloud=new THREE.MeshLambertMaterial({vertexColors:true});

/* ============ WORLD ============ */
const W=new VB();

function buildIsland(){
  const cx=-46,cz=-26,rx=30,rz=32;
  W.ell(cx,cz,rx,rz,(x,z,d)=>{
    const north=clamp((cz+rz-z)/(2*rz),0,1);
    let h=Math.round(3+11*Math.pow(north,1.25)+(hash3(x,3,z)-0.5)*2.4);
    h=clamp(h,3,17);
    if(d>0.70)h=Math.min(h,4+Math.round((1-d)*6));
    for(let y=-6;y<=h;y++){
      let c;
      if(y<=0)c=PAL.wetrock;
      else if(y===h)c=(z>cz+rz-10&&x<-16)?PAL.sand:((hash3(x,21,z)>0.55)?PAL.grassD:PAL.grass);
      else if(y>h-3)c=PAL.dirt;
      else c=PAL.stone;
      W.set(x,y,z,c);
    }
  });
  // flatten the upper town
  for(let x=-66;x<=-22;x++)for(let z=-54;z<=-14;z++){
    if(!W.has(x,3,z))continue;
    for(let y=13;y<=30;y++)W.del(x,y,z);
    const top=(x>-58&&x<-26&&z>-44&&z<-16&&hash3(x,9,z)<0.42)?PAL.cobble:PAL.grass;
    for(let y=1;y<=12;y++)W.set(x,y,z,y===12?top:PAL.stone);
  }
  // rock shelf + boulders along the harbour shore
  for(let x=-60;x<=-14;x+=1){
    for(let z=2;z<=8;z++){
      if(W.has(x,0,z))continue;
      if(hash3(x,31,z)>0.62){W.disc(x,z,-1,1+Math.round(hash3(x,2,z)*1.6),PAL.wetrock);}
    }
  }
}

function buildQuay(){
  const x0=-56,x1=-12,z0=6,z1=16,top=5;
  for(let x=x0;x<=x1;x++)for(let z=z0;z<=z1;z++)
    for(let y=-6;y<=top;y++)W.set(x,y,z,y===top?PAL.cobble:PAL.quarrel);
  // parapet with a gap at the slipway
  for(let x=x0;x<=x1;x++) if(!(x>-26&&x<-16)) W.box(x,x,6,6,z1,z1,PAL.stoneL);
  for(let z=z0;z<=z1;z++) W.box(x1,x1,6,6,z,z,PAL.stoneL);
  // steps down the east face into the water
  for(let i=0;i<6;i++) W.box(x1+1+i,x1+1+i,-2,5-i,11,14,PAL.stoneL);
  // bollards
  for(let x=x0+3;x<=x1-4;x+=7){W.box(x,x,6,7,z1-2,z1-2,PAL.iron);W.set(x,8,z1-2,PAL.stoneL);}
  // lamp posts
  [-46,-33,-21].forEach(lx=>{
    W.box(lx,lx,6,11,z1-3,z1-3,PAL.iron);
    W.box(lx-1,lx+1,12,12,z1-4,z1-2,PAL.iron);
    W.set(lx,12,z1-3,0xffd08a,1);
  });
  // derrick crane over the water
  const cx0=-20,cz0=12;
  W.box(cx0-1,cx0+1,6,8,cz0-1,cz0+1,PAL.stoneL);
  W.box(cx0,cx0,9,16,cz0,cz0,PAL.timber);
  for(let i=0;i<=8;i++)W.set(cx0,16-Math.round(i*0.55),cz0+i,PAL.timber);
  W.box(cx0-2,cx0-1,14,15,cz0-2,cz0,PAL.timberD);
  W.set(cx0,12,cz0+8,PAL.iron);W.box(cx0, cx0,13,15,cz0+8,cz0+8,PAL.iron);
  W.box(cx0-1,cx0+1,10,12,cz0+7,cz0+9,PAL.timberD); // dangling crate
}

function roofHouse(x,z,w,d,h,cw,cr){
  const gy=W.surface(x,z);
  W.box(x,x+w,gy+1,gy+h,z,z+d,cw);
  W.roof(x,x+w,z,z+d,gy+h+1,cr,3);
  const wy=gy+3;
  for(let i=x+1;i<x+w;i+=2){W.set(i,wy,z,0xffc874,1);W.set(i,wy,z+d,0xffc874,1);}
  for(let j=z+1;j<z+d;j+=2){W.set(x,wy,j,0xffc874,1);W.set(x+w,wy,j,0xffc874,1);}
  W.box(x+(w>>1),x+(w>>1),gy+1,gy+2,z,z,PAL.timberD);
  const cxx=x+w, czz=z+(d>3?1:0);
  W.box(cxx,cxx+1,gy+h,gy+h+4,czz,czz+1,PAL.stoneD);
}
function buildTown(){
  const rnd=rng(7311);
  for(let x=-62;x<=-26;x+=10)for(let z=-52;z<=-18;z+=9){
    if(rnd()<0.24)continue;
    if(x>-18&&z>-20)continue;
    const w=4+Math.floor(rnd()*4),d=4+Math.floor(rnd()*4),h=3+Math.floor(rnd()*4);
    const cw=rnd()>0.55?PAL.plaster:PAL.plasterW;
    const cr=rnd()>0.42?PAL.tile:PAL.slate;
    roofHouse(x,z,w,d,h,cw,cr);
  }
  // harbour wall along the upper town, garden terraces
  for(let x=-66;x<=-16;x++){
    const gy=W.surface(x,10);
    if(gy>2)W.box(x,x,1,gy,x,x,PAL.stoneL);
  }
  // sail-makers' lawn with cloth laid out
  for(let i=0;i<5;i++){
    const x=-52+i*5,z=-30;
    for(let a=0;a<4;a++)W.box(x,x+3,-0+0,0,z+a,z+a+2,i%2?PAL.white:PAL.sail);
  }
}
function buildChurch(){
  const x=-58,z=-46,gy=W.surface(x,z);
  W.box(x,x+13,gy+1,gy+7,z,z+8,PAL.plasterW);
  W.roof(x,x+13,z,z+8,gy+8,PAL.slate,4);
  for(let i=x+2;i<x+12;i+=3){W.set(i,gy+4,z,0xffc874,1);}
  W.box(x-2,x+3,gy+1,gy+24,z+1,z+6,PAL.stoneL);
  W.pyramid(x-3,x+4,z,z+7,gy+25,PAL.slate);
  W.box(x-2,x+2,gy+20,gy+21,z+7,z+7,PAL.iron);
  W.set(x+1,gy+20,z+7,0xfff0c0,1);   // clock
  W.box(x,x+2,gy+1,gy+2,z+4,z+4,PAL.timberD);
}
function buildWarehouse(){
  const x0=-52,x1=-20,z0=6,z1=13,gy=5;
  W.box(x0,x1,gy+1,gy+12,z0,z1,PAL.plaster);
  W.roof(x0,x1,z0,z1,gy+13,PAL.slate,4);
  paintText(W,(x0+x1)/2,gy+9,z1,'HARBOR',0x203038,[1,0,0],[0,1,0],[0,0,0]);
  paintText(W,(x0+x1)/2,gy+6,z1,'MERIDIAN',0xbb3f33,[1,0,0],[0,1,0],[0,0,0]);
  for(let x=x0+3;x<x1-2;x+=4)W.set(x,gy+3,z1,0xffc874,1);
  W.box(x0+12,x0+16,gy+1,gy+4,z1,z1,PAL.timberD);
  // chimney
  W.box(x1-3,x1-2,gy+13,gy+19,z0+2,z0+3,PAL.stoneD);
  smokeAt(x1-2.5,gy+20,z0+2.5,0.6);
}
function buildWindmill(){
  const x=-58,z=-22,gy=W.surface(x,z);
  for(let i=0;i<=9;i++){const r=5-i*0.17;W.disc(x,z,gy+i,r,i%2?PAL.plaster:PAL.plasterW);}
  W.disc(x,z,gy+10,4.2,PAL.timberD);
  W.pyramid(x-3,x+3,z-3,z+3,gy+11,PAL.slate);
  const g=new THREE.Group();g.position.set(x,gy+13,z+6);
  const rot=new THREE.Group();g.add(rot);
  const mb=new THREE.MeshLambertMaterial({color:0x6b4a32});
  for(let i=0;i<4;i++){
    const p=new THREE.Group();p.rotation.z=i*Math.PI/2;
    const m=new THREE.Mesh(new THREE.BoxGeometry(1.3,13,0.7),mb);m.position.y=7;m.castShadow=true;
    const lat=new THREE.Mesh(new THREE.BoxGeometry(4.5,10,0.35),new THREE.MeshLambertMaterial({color:0x8b6a45}));
    lat.position.y=7.5;p.add(m);p.add(lat);rot.add(p);
  }
  scene.add(g);ANIM.mill=rot;
}
function buildHeadland(){
  const cx=44,cz=36,rx=15,rz=13;
  W.ell(cx,cz,rx,rz,(x,z,d)=>{
    let h=Math.round(5+9*(1-d)+(hash3(x,5,z)-0.5)*2.5);
    h=clamp(h,3,13);
    if(d>0.74)h=Math.min(h,4+Math.round((1-d)*5));
    for(let y=-6;y<=h;y++){
      let c = y<=0?PAL.wetrock : (y===h?((hash3(x,13,z)>0.5)?PAL.grass:PAL.rockL) : (y>h-3?PAL.rock:PAL.stone));
      W.set(x,y,z,c);
    }
  });
  for(let i=0;i<40;i++){
    const a=hash3(i,3,9)*Math.PI*2,r=6+hash3(i,7,1)*10;
    const px=Math.round(44+Math.cos(a)*r),pz=Math.round(36+Math.sin(a)*r*0.8);
    if(!W.has(px,1,pz))W.disc(px,pz,-1,1+Math.round(hash3(px,1,pz)),PAL.rock);
  }
}
function buildLighthouse(){
  const bx=44,bz=36,by=W.surface(bx,bz);
  for(let i=0;i<26;i++){
    const r=5-i*0.115;
    W.disc(bx,bz,by+1+i,r,(Math.floor(i/6)%2===0)?PAL.white:PAL.port);
  }
  const ty=by+27;
  W.disc(bx,bz,ty,4.6,PAL.stoneD);
  for(let a=0;a<18;a++){const ang=a/18*Math.PI*2;W.set(bx+Math.cos(ang)*4.2,ty+1,bz+Math.sin(ang)*4.2,PAL.iron);}
  W.disc(bx,bz,ty+2,3.1,PAL.iron);
  W.disc(bx,bz,ty+3,2.7,0xffd489,1);
  W.disc(bx,bz,ty+4,2.7,0xffd489,1);
  W.disc(bx,bz,ty+5,3.2,PAL.iron);
  W.pyramid(bx-2,bx+2,bz-2,bz+2,ty+6,PAL.port);
  W.set(bx,ty+9,bz,0xff5a4a,1);
  // keeper's cottage
  const cx=36,cz=30,gy=W.surface(cx,cz);
  W.box(cx,cx+7,gy+1,gy+5,cz,cz+5,PAL.plasterW);
  W.roof(cx,cx+7,cz,cz+5,gy+6,PAL.slate,3);
  W.set(cx+3,gy+3,cz+5,0xffc874,1);
  // fence
  for(let i=0;i<16;i++)W.box(30+i,30+i,gy+0,gy+2,44,44,PAL.timberD);
  smokeAt(cx+6,gy+9,cz+1,0.45);
}
function buildBreakwater(){
  for(let x=-34;x<=6;x++){
    for(let y=-4;y<=4;y++){const w=Math.max(1,4-y);W.boxJ?0:0;W.box(x,x,y,y,38-w,38+w,PAL.rock);}
    W.box(x,x,5,5,37,39,PAL.stoneD);
  }
  for(let x=-34;x<=6;x+=2)for(let z=33;z<=35;z++) if(hash3(x,44,z)>0.6) W.box(x,x,-3,-1,z,z,PAL.rockL);
  // beacon at the western head
  const bx=-30,bz=37;
  W.box(bx-1,bx+1,4,10,bz-1,bz+1,PAL.white);
  W.box(bx-1,bx+1,8,9,bz-1,bz+1,PAL.port);
  W.box(bx-1,bx+1,11,12,bz-1,bz+1,PAL.iron);
  W.set(bx,12,bz,0xff6a4a,1);
  // channel beacon further out
  W.box(14,14,-2,4,26,26,PAL.iron);
}
function buildDetails(){
  const rnd=rng(2202);
  // casks and crates on the quay
  for(let i=0;i<26;i++){
    const x=-54+Math.floor(rnd()*40),z=8+Math.floor(rnd()*7),k=rnd();
    if(k>0.55){const s=1+Math.floor(rnd()*2);W.box(x,x+s,6,6+s,z,z+s,PAL.timberD);}
    else if(k>0.3){W.disc(x,z,6,1.4,PAL.timber);W.disc(x,z,7,1.3,PAL.timber);}
    else {W.box(x,x+1,6,7,z,z+1,PAL.timber);}
  }
  // market awnings
  for(let i=0;i<3;i++){
    const x=-44+i*9,z=9;
    W.box(x,x+5,6,7,z,z+2,PAL.timberD);
    for(let a=0;a<6;a++)W.set(x-1+a,8,z-1,(a%2)?PAL.white:PAL.port);
    W.box(x,x+5,6,7,z+3,z+4,i%2?PAL.ochre:PAL.sand);
  }
  // cart
  W.box(-34, -29,6,8,12,13,PAL.timber);
  W.disc(-33,14,6,1.5,PAL.timberD);W.disc(-30,14,6,1.5,PAL.timberD);
  // coils of rope
  for(let i=0;i<5;i++){const x=-50+i*8,z=15;
    W.disc(x,z,6,2.2,PAL.sand);W.disc(x,z,7,1.4,PAL.cobble);}
  // path up to the town
  for(let z=5;z<=11;z++)W.box(-19,-17,6,12,z,z,PAL.cobble);
}
function smokeAt(x,y,z,s){SMOKE.push(makePuffSet(x,y,z,s));}

/* clouds */
function cloudGeo(seed){
  const vb=new VB(),rnd=rng(seed),n=6+Math.floor(rnd()*8);
  for(let i=0;i<n;i++){
    const px=Math.round((rnd()-0.5)*34),pz=Math.round((rnd()-0.5)*18),py=Math.round(rnd()*4);
    const r=4+Math.round(rnd()*5);
    for(let y=-3;y<=Math.round(r*0.6);y++){
      const rr=r*(1-Math.abs(y+1)/(r*1.15));
      if(rr>0.4)vb.disc(px,pz,py+y,rr,y<0?0xcfd8e4:0xffffff);
    }
  }
  return vb.geometry(0);
}

/* ============ ship (local coords, bow at −z, waterline y=0) ============ */
const SB=new VB();
const HULL=[[0,1.0,1.2,3.4],[0.10,2.2,2.6,3.0],[0.22,3.8,4.2,2.7],[0.40,5.2,5.0,2.5],
            [0.60,5.6,4.9,2.5],[0.78,5.2,4.2,2.9],[0.92,4.2,3.4,3.6],[1,3.2,2.6,4.2]];
function prof(t){for(let i=0;i<HULL.length-1;i++){if(t<=HULL[i+1][0]){
  const a=HULL[i],b=HULL[i+1],k=(t-a[0])/((b[0]-a[0])||1);
  return [lerp(a[1],b[1],k),lerp(a[2],b[2],k),lerp(a[3],b[3],k)];}}
  const l=HULL[HULL.length-1];return [l[1],l[2],l[3]];}

function buildHull(){
  for(let z=-17;z<=17;z++){
    const t=(z+17)/34,p=prof(t),hw=Math.max(0,Math.round(p[0])),kd=Math.round(p[1]),sh=Math.round(p[2]);
    for(let x=-hw;x<=hw;x++)for(let y=-kd;y<=sh;y++){
      let c;
      if(y<=-1)c=PAL.hullD; else if(y<=1)c=PAL.hull; else if(y===2)c=PAL.ochre; else c=PAL.hull;
      if(t>0.80&&(Math.abs(x)>=hw-1||z===17)&&y>=2)c=PAL.white;
      if(y===2&&Math.abs(x)===hw&&t>0.16&&t<0.82&&Math.abs(z%4)<=0.6)c=0x1a222b;
      if(y===sh){ c = (Math.abs(x)===hw)?0xdcc9a8:PAL.deck; }
      SB.set(x,y,z,c);
    }
    if(z===17)for(let x=-2;x<=2;x+=2)SB.set(x,4,17,0xffc874,1);
  }
  // bowsprit + jib boom
  for(let i=0;i<=11;i++)SB.set(0,4+Math.round(i*0.45),-17-i,PAL.timber);
  // masts
  const masts=[{z:-9,top:30,yards:[13,19,25]},{z:0,top:34,yards:[14,21,27]},{z:8,top:26,yards:[12,17,22]}];
  ANIM.masts=masts;
  masts.forEach(m=>{
    const dy=Math.round(prof((m.z+17)/34)[2]);
    for(let y=dy;y<=m.top;y++)SB.set(0,y,m.z,y>m.yards[2]?PAL.timber:PAL.timberD);
    m.yards.forEach((yy,i)=>{const w=(i===0)?[8,10,6.5][masts.indexOf(m)]:(i===1)?[6.5,8,5][masts.indexOf(m)]:[5,6,4][masts.indexOf(m)];
      SB.box(-Math.round(w),Math.round(w),yy,yy,m.z,m.z,PAL.timber);});
  });
  // spanker boom
  SB.box(0,0,6,6,8,15,PAL.timber);
  // anchor & chain
  for(let i=0;i<6;i++)SB.set(0,2-i,-17-1-Math.round(i*0.6),PAL.iron);
  SB.box(-1,1,-1,1,-24,-23,PAL.iron);
  // stern lanterns
  SB.set(-4,5,16,0xffc874,1);SB.set(4,5,16,0xffc874,1);
  // davits + ship's boat
  SB.box(5,5,1,4,6,6,PAL.timberD);SB.box(-5,-5,1,4,6,6,PAL.timberD);
  SB.box(-2,2,0,1,4,9,0xa9a394);
  // flag (its own mesh)
  const FB=new VB();
  for(let x=1;x<=9;x++)for(let y=0;y<=5;y++){
    const bend=Math.round(Math.sin(x*0.7)*0.8);
    let c=0xc0392b;
    if(x===5||y===2)c=0xf4ead6;
    FB.set(x,35+y,bend,c);
  }
  ANIM.flagGeo=FB.geometry(0);
  // rigging
  const pts=[];
  const seg=(a,b)=>{pts.push(a[0],a[1],a[2],b[0],b[1],b[2]);};
  masts.forEach((m,i)=>{
    const ys=[[8,10,6.5],[6.5,8,5],[5,6,4]][i].map((w,j)=>({w:Math.round(w),y:m.yards[j]}));
    ys.forEach(o=>{seg([-5,3,m.z],[-o.w,o.y,m.z]);seg([5,3,m.z],[o.w,o.y,m.z]);});
    seg([-6,m.yards[0],m.z],[-6,m.top,m.z]);seg([6,m.yards[0],m.z],[6,m.top,m.z]);
  });
  seg([0,8,-28],[0,30,-9]);seg([0,29,-9],[0,34,0]);seg([0,33,0],[0,26,8]);seg([0,25,8],[0,4,16]);
  seg([0,7,-22],[0,13,-9]);seg([3,25,0],[8,6,14]);seg([-3,25,0],[-8,6,14]);
  const rg=new THREE.BufferGeometry();
  rg.setAttribute('position',new THREE.Float32BufferAttribute(pts,3));
  ANIM.rigGeo=rg;
}

/* sails */
function sailSheet(vb,mz,y0,y1,w,bulge){
  for(let x=-w;x<=w;x++){
    const u=(x+w)/(2*w),b0=Math.sin(Math.PI*u);
    for(let y=y0;y<=y1;y++){
      const v=(y-y0)/((y1-y0)||1);
      const belly=Math.sin(Math.PI*clamp(v,0,1));
      const b=Math.round(bulge*b0*(0.42+0.58*belly));
      let c=PAL.sail;
      if(v>0.93)c=0xd8c4a0;
      if(Math.abs(v-0.46)<0.04)c=0xdcc9a8;
      vb.set(x,y,mz-bullgeSign(bulge)*b,shade(c,0.9+0.16*b0));
    }
  }
}
function bullgeSign(b){return b>=0?1:-1;}
function furlSheet(vb,mz,y,w){
  for(let x=-w;x<=w;x++){vb.set(x,y+1,mz,0xc9bfa6);
    if(x%4===0)vb.set(x,y,mz,0xbdb29a);}
}
function buildSailGeo(set){
  const sa=new VB();
  const Y=[[8,6.5,5],[10,8,6],[6.5,5,4]];
  ANIM.masts.forEach((m,mi)=>{
    const ws=Y[mi];
    if(set){
      sailSheet(sa,m.z,m.yards[0]+2,m.yards[1]-2,ws[0],-1);
      sailSheet(sa,m.z,m.yards[1]+2,m.yards[2]-2,ws[1],-1);
      sailSheet(sa,m.z,m.yards[2]+2,m.top-3,ws[2],-1);
    }else{
      m.yards.forEach((yy,i)=>furlSheet(sa,m.z,yy,ws[i]));
    }
  });
  if(set){
    // jib
    for(let z=-24;z<=-9;z++){
      const s=(-z-9)/15, ylo=8, yhi=Math.round(lerp(24,7,s));
      const u=(z+24)/15, b=Math.round(2.2*Math.sin(Math.PI*clamp(u,0,1)));
      for(let y=ylo;y<=yhi;y++)sa.set(b,y,z,shade(PAL.sail,0.92+0.12*(y-ylo)/(yhi-ylo||1)));
    }
    // spanker
    for(let z=8;z<=15;z++){
      const t=(z-8)/7;
      for(let y=7;y<=Math.round(lerp(18,8,t));y++)sa.set(3,y,z,shade(PAL.sail,0.94+0.1*(1-t)));
    }
  }else{
    for(let z=8;z<=15;z++)sa.set(3,8,z,0xc9bfa6);
    for(let z=-22;z<=-10;z++)sa.set(1,8,z,0xc9bfa6);
  }
  return sa.geometry(0);
}

/* small boats */
function boatGeo(scale,long){
  const vb=new VB();
  for(let z=-long/2;z<=long/2;z++){
    const t=(z+long/2)/long, hw=Math.max(0,Math.round(1.4*Math.sin(Math.PI*Math.pow(t,0.7))+ (t>0.8?0.5:0)));
    for(let x=-hw;x<=hw;x++){vb.set(x,-1,z,0x8b6a45);if(hw>0&&Math.abs(x)===hw)vb.set(x,0,z,0xa9a394);}
  }
  vb.box(-1,1,0,2,0,0,PAL.timberD);
  vb.set(0,3,-1,0xffcf8a,1);
  vb.set(-1,1,2,0xd8cbb2,1);vb.set(1,1,-2,0xc9a06a,1);
  vb.set(-1,1,-2,0x8b6a45,1);
  return vb.geometry(0);
}

/* ============ build everything ============ */
buildIsland();buildQuay();buildTown();buildChurch();buildWarehouse();buildWindmill();
buildHeadland();buildLighthouse();buildBreakwater();buildDetails();buildHull();

const worldSolid=new THREE.Mesh(W.geometry(0),matSolid);
worldSolid.castShadow=true;worldSolid.receiveShadow=true;scene.add(worldSolid);
const worldEmis=new THREE.Mesh(W.geometry(1),matEmis);scene.add(worldEmis);

let voxTotal=W.occ.size, facTotal=worldSolid.geometry.attributes.position.count/4;

const shipG=new THREE.Group();shipG.position.set(0,0,15);shipG.rotation.y=0.45;scene.add(shipG);
const shipSolid=new THREE.Mesh(SB.geometry(0),matSolid);
shipSolid.castShadow=true;shipSolid.receiveShadow=true;shipG.add(shipSolid);
const shipEmis=new THREE.Mesh(SB.geometry(1),matEmis);shipG.add(shipEmis);
voxTotal+=SB.occ.size;facTotal+=shipSolid.geometry.attributes.position.count/4;

let sailMesh=new THREE.Mesh(buildSailGeo(true),matSolid);shipG.add(sailMesh);
const rigLines=new THREE.LineSegments(ANIM.rigGeo,new THREE.LineBasicMaterial({color:0x2b3038,transparent:true,opacity:0.9}));
shipG.add(rigLines);
const flagMesh=new THREE.Mesh(ANIM.flagGeo,matSolid);flagMesh.castShadow=true;shipG.add(flagMesh);

/* clouds */
const clouds=[];
for(let i=0;i<9;i++){
  const m=new THREE.Mesh(cloudGeo(100+i*37),matCloud);
  m.position.set(-260+i*66+hash3(i,2,7)*40, 58+hash3(i,5,2)*26, -120+hash3(i,9,1)*260);
  scene.add(m);clouds.push({m,s:0.5+hash3(i,3,3)*0.9});
}

/* gulls */
const gulls=[];
const gMat=new THREE.MeshLambertMaterial({color:0xf4ead6});
for(let i=0;i<8;i++){
  const g=new THREE.Group();
  const body=new THREE.Mesh(new THREE.BoxGeometry(1.6,0.8,2.4),gMat);g.add(body);
  const wl=new THREE.Mesh(new THREE.BoxGeometry(3,0.28,1),gMat);wl.position.x=-2;
  const wr=new THREE.Mesh(new THREE.BoxGeometry(3,0.28,1),gMat);wr.position.x=2;
  g.add(wl);g.add(wr);
  g.userData={wl,wr,r:26+hash3(i,4,4)*44,a:hash3(i,1,2)*6.28,y:20+hash3(i,6,5)*16,
    cx:-10+hash3(i,8,1)*40,cz:14+hash3(i,3,7)*30,s:0.35+hash3(i,2,6)*0.3};
  scene.add(g);gulls.push(g);
}

/* smoke puffs */
const SMOKE=[];
function makePuffSet(x,y,z,s){
  const arr=[];
  for(let i=0;i<7;i++){
    const m=new THREE.Mesh(new THREE.BoxGeometry(1,1,1),
      new THREE.MeshBasicMaterial({color:0xd8dfe8,transparent:true,opacity:0}));
    m.position.set(x,y,z);scene.add(m);
    arr.push({m,t:i*0.42,s});
  }
  return {x,y,z,puffs:arr};
}

/* buoys & boats */
const buoyVB=new VB();buoyVB.box(0,0,-1,3,0,0,PAL.port);buoyVB.set(0,4,0,0xffd489,1);
const buoy1=new THREE.Mesh(buoyVB.geometry(0),matSolid);scene.add(buoy1);buoy1.position.set(14,0,26);
const buoy2=new THREE.Mesh(buoyVB.geometry(0),matSolid);scene.add(buoy2);buoy2.position.set(20,0,44);
const skiff=new THREE.Mesh(boatGeo(1,9),matSolid);skiff.castShadow=true;scene.add(skiff);
const rowboat=new THREE.Mesh(boatGeo(1,8),matSolid);rowboat.castShadow=true;scene.add(rowboat);

const farVB=new VB();
for(let z=-14;z<=14;z++){const t=(z+14)/28,hw=Math.round(3.2*Math.sin(Math.PI*Math.pow(clamp(t,0,1),0.7)));
  for(let x=-hw;x<=hw;x++){farVB.set(x,-1,z,0x33424f);farVB.set(x,0,z,0x2c3b49);}}
for(let i=0;i<2;i++)farVB.box(0,0,1,12+i*4,0,0,PAL.timber);
farVB.box(-2,2,14,16,0,0,PAL.white);farVB.box(-1,1,18,22,0,0,PAL.timber);farVB.box(0,0,23,26,0,0,PAL.timber);
const farShip=new THREE.Mesh(farVB.geometry(0),matSolid);farShip.castShadow=true;scene.add(farShip);

/* glows, beam, point lights */
function glowTex(){
  const n=64,cv=document.createElement('canvas');cv.width=cv.height=n;
  const g=cv.getContext('2d'),grd=g.createRadialGradient(n/2,n/2,0,n/2,n/2,n/2);
  grd.addColorStop(0,'rgba(255,238,200,1)');grd.addColorStop(0.32,'rgba(255,214,150,0.55)');
  grd.addColorStop(1,'rgba(255,190,120,0)');
  g.fillStyle=grd;g.fillRect(0,0,n,n);
  const t=new THREE.CanvasTexture(cv);return t;
}
const GT=glowTex();
const glows=[];
function addGlow(x,y,z,s,base){
  const sp=new THREE.Sprite(new THREE.SpriteMaterial({map:GT,blending:THREE.AdditiveBlending,
    transparent:true,depthWrite:false,opacity:0}));
  sp.position.set(x,y,z);sp.scale.setScalar(s);scene.add(sp);glows.push({sp,s:s*base});return sp;
}
addGlow(44,by3(),36,26,2.4);
function by3(){return 34;}
[[-46,13,13],[-33,13,13],[-21,13,13]].forEach(p=>addGlow(p[0],p[1],p[2],13,1.2));
addGlow(-30,12,37,11,1.3);
const shipGlowA=addGlow(-4,6,16,9,1.0), shipGlowB=addGlow(4,6,16,9,1.0);

const beamG=new THREE.Group();scene.add(beamG);beamG.position.set(44,34,36);
const beamMat=new THREE.MeshBasicMaterial({color:0xffe6b4,transparent:true,opacity:0,
  blending:THREE.AdditiveBlending,depthWrite:false,side:THREE.DoubleSide});
const beamA=new THREE.Mesh(new THREE.ConeGeometry(15,150,26,1,true),beamMat);
beamA.rotation.x=-Math.PI/2;beamA.position.z=75;beamG.add(beamA);
const beamMat2=beamMat.clone();
const beamB=new THREE.Mesh(new THREE.ConeGeometry(6,120,20,1,true),beamMat2);
beamB.rotation.x=-Math.PI/2;beamB.position.z=60;beamG.add(beamB);

const lampLights=[];
[[-46,13,13],[-33,13,13],[-21,13,13],[44,34,36],[-30,12,37]].forEach(p=>{
  const L=new THREE.PointLight(0xffca7a,0,60,1.6);L.position.set(p[0],p[1],p[2]);scene.add(L);lampLights.push(L);
});
const shipLamp=new THREE.PointLight(0xffc874,0,34,1.6);shipLamp.position.set(0,6,16);shipG.add(shipLamp);

/* far sea disc so the horizon never shows void */
const farSea=new THREE.Mesh(new THREE.CircleGeometry(1600,48).rotateX(-Math.PI/2),
  new THREE.MeshBasicMaterial({color:0x2f5a6e}));
farSea.position.y=-2.4;scene.add(farSea);

/* ============ water mask + instanced voxel sea ============ */
const MRES=280,MHALF=140;
const landArr=new Uint8Array(MRES*MRES);
for(const k of W.occ){
  const x=(k%2048)-1024,z=Math.floor(k/4194304)-1024,y=(Math.floor(k/2048)%2048)-1024;
  if(y>=0){const ix=x+MHALF,iz=z+MHALF;if(ix>=0&&ix<MRES&&iz>=0&&iz<MRES)landArr[ix+iz*MRES]=1;}
}
const distArr=new Int16Array(MRES*MRES).fill(-1);
{const q=[];for(let i=0;i<landArr.length;i++)if(landArr[i]){distArr[i]=0;q.push(i);}
 let head=0;
 while(head<q.length){const i=q[head++],d=distArr[i]+1,x=i%MRES,z=(i/MRES)|0;
  for(let ox=-1;ox<=1;ox++)for(let oz=-1;oz<=1;oz++){
    const nx=x+ox,nz=z+oz;if(nx<0||nz<0||nx>=MRES||nz>=MRES)continue;
    const j=nx+nz*MRES;if(distArr[j]===-1||distArr[j]>d){distArr[j]=d;q.push(j);}
  }}
}
const maskData=new Uint8Array(MRES*MRES*4);
for(let i=0;i<MRES*MRES;i++){
  const d=distArr[i]<0?60:distArr[i];
  const v=clamp(Math.round((Math.min(d,44)/44)*255),0,255);
  maskData[i*4]=v;maskData[i*4+1]=v;maskData[i*4+2]=v;maskData[i*4+3]=255;
}
const maskTex=new THREE.DataTexture(maskData,MRES,MRES,THREE.RGBAFormat,THREE.UnsignedByteType);
maskTex.wrapS=maskTex.wrapT=THREE.ClampToEdgeWrapping;
maskTex.magFilter=THREE.LinearFilter;maskTex.minFilter=THREE.LinearFilter;
maskTex.generateMipmaps=false;maskTex.needsUpdate=true;

const WAVES=`
float wv(float x,float z,float t){
  float h=0.62*sin(x*0.126+z*0.083+t*1.05)+0.44*sin(x*0.071-z*0.157+t*0.72)
        +0.30*sin(x*0.31+z*0.24+t*1.93)+0.18*sin(x*0.52-z*0.41+t*2.71);
  return h;}`;
function waveCPU(x,z,t){
  return 0.62*Math.sin(x*0.126+z*0.083+t*1.05)+0.44*Math.sin(x*0.071-z*0.157+t*0.72)
       +0.30*Math.sin(x*0.31+z*0.24+t*1.93)+0.18*Math.sin(x*0.52-z*0.41+t*2.71);
}
const wVert=`
uniform float uTime,uBase,uHalf,uAmp,uSunInt,uFogD;
uniform sampler2D uMask;
uniform vec3 uSunDir,uSunCol,uAmbCol,uSkyCol,uDeep,uShal,uFoamCol,uShip,uFogCol;
varying vec3 vCol;varying float vFog;
${WAVES}
float hsh(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
void main(){
  vec3 ip=(instanceMatrix*vec4(0.0,0.0,0.0,1.0)).xyz;
  float d=texture2D(uMask,(ip.xz+140.0)/280.0).r*44.0;
  float amp=mix(0.30,1.0,smoothstep(5.0,46.0,d))*uAmp;
  float h=wv(ip.x,ip.z,uTime)*amp;
  h=floor(h*3.0+0.5)/3.0;
  vec3 wp=(instanceMatrix*vec4(position,1.0)).xyz;
  wp.y+=h+uBase-uHalf;
  vec4 mv=modelViewMatrix*vec4(wp,1.0);
  gl_Position=projectionMatrix*mv;
  vFog=-mv.z;
  vec3 n=normal;
  float shallow=1.0-smoothstep(3.0,24.0,d);
  vec3 base=mix(uDeep,uShal,shallow);
  float foam=1.0-smoothstep(1.0,6.0,d);
  float crest=smoothstep(0.45,0.95,h/max(amp,0.001));
  float ds=length(wp.xz-uShip.xz);
  float wake=(1.0-smoothstep(12.0,21.0,ds))*0.7;
  float f=clamp(max(foam*0.85*(0.62+0.38*sin(uTime*2.1+d*0.8)),max(crest*0.5,wake)),0.0,1.0);
  float ndl=max(dot(n,uSunDir),0.0);
  vec3 lit=base*(uAmbCol+uSunCol*uSunInt*ndl);
  vec3 V=normalize(cameraPosition-wp);
  float spec=pow(max(dot(n,normalize(uSunDir+V)),0.0),30.0)*uSunInt;
  spec*=0.32+0.9*hsh(floor(wp.xz*0.5)+floor(wp.y*3.0));
  lit+=spec*uSunCol*0.8;
  float fres=1.0-abs(n.y);
  lit=mix(lit,uSkyCol,fres*0.22);
  lit=mix(lit,uFoamCol,f);
  vCol=lit;
}`;
const wFrag=`
precision highp float;varying vec3 vCol;varying float vFog;
uniform vec3 uFogCol;uniform float uFogD;
void main(){float f=clamp(1.0-exp(-uFogD*uFogD*vFog*vFog),0.0,1.0);
  gl_FragColor=vec4(mix(vCol,uFogCol,f),1.0);}`;

function waterMat(tile,h,amp){
  return new THREE.ShaderMaterial({
    uniforms:{uTime:{value:0},uBase:{value:0},uHalf:{value:h/2},uAmp:{value:amp},uSunInt:{value:1},
      uMask:{value:maskTex},uSunDir:{value:new V3(0,1,0)},uSunCol:{value:new C3()},uAmbCol:{value:new C3()},
      uSkyCol:{value:new C3()},uDeep:{value:new C3()},uShal:{value:new C3()},uFoamCol:{value:new C3(0xf2ead6)},
      uShip:{value:new V3()},uFogCol:{value:new C3()},uFogD:{value:0.0042}},
    vertexShader:wVert,fragmentShader:wFog});
}
const mats=[];
function seaGrid(step,extent,tile,h,amp){
  const mat=waterMat(tile,h,amp);mats.push(mat);
  const n=Math.floor(extent*2/step)+1,cells=[];
  for(let i=0;i<n;i++)for(let j=0;j<n;j++){
    const x=-extent+i*step,z=-extent+j*step;
    const ix=Math.round(x)+MHALF,iz=Math.round(z)+MHALF;
    if(landArr[clamp(ix,0,MRES-1)+clamp(iz,0,MRES-1)])continue;
    cells.push([x,z]);
  }
  const mesh=new THREE.InstancedMesh(new THREE.BoxGeometry(tile,h,tile),mat,cells.length);
  const dummy=new THREE.Object3D();
  cells.forEach((c,i)=>{dummy.position.set(c[0],0,c[1]);dummy.updateMatrix();mesh.setMatrixAt(i,dummy.matrix);});
  mesh.instanceMatrix.needsUpdate=true;mesh.frustumCulled=false;
  scene.add(mesh);return mesh;
}
let farGuard=true;
seaGrid(3,118,3,14,1.0);
seaGrid(13,330,13,26,1.7);

/* ============ hour / palette ============ */
const KEY=[
 {h:0,  top:0x0a1626,hor:0x16263c,sea:0x101e2c,sun:0xaebfd8,sunI:0.34,amb:0x2a3a52,fog:0x16263c,fogD:0.0060,night:1,   cloud:0x27324a},
 {h:4.6,top:0x101f38,hor:0x2c3c56,sea:0x16273a,sun:0xc08f74,sunI:0.34,amb:0x33415c,fog:0x263450,fogD:0.0074,night:0.92,cloud:0x4a4a63},
 {h:6.2,top:0x2a5878,hor:0xef9f62,sea:0x2f5a6e,sun:0xffb267,sunI:0.86,amb:0x53607a,fog:0xa97a63,fogD:0.0068,night:0.22,cloud:0xf2c9a4},
 {h:8.1,top:0x3c7fa4,hor:0xbfd8e2,sea:0x3a7288,sun:0xfff2d6,sunI:1.12,amb:0x7d93a6,fog:0x9dbccb,fogD:0.0044,night:0.02,cloud:0xfaf3e4},
 {h:13, top:0x4f95ba,hor:0xcde4ec,sea:0x3f7e97,sun:0xffffff,sunI:1.26,amb:0x8fa8ba,fog:0xa8c6d6,fogD:0.0033,night:0,    cloud:0xffffff},
 {h:16.6,top:0x42839f,hor:0xe8c79a,sea:0x3a7488,sun:0xffe0ad,sunI:1.06,amb:0x82939f,fog:0xc0a98f,fogD:0.0047,night:0.03,cloud:0xf6dcbd},
 {h:18.6,top:0x21405f,hor:0xdb6b48,sea:0x24485c,sun:0xff7c47,sunI:0.62,amb:0x46526c,fog:0x8f4f45,fogD:0.0066,night:0.45,cloud:0xc9745c},
 {h:20.4,top:0x12233c,hor:0x3a4a68,sea:0x142434,sun:0x93a8c6,sunI:0.36,amb:0x2c3a54,fog:0x2b3c58,fogD:0.0072,night:0.94,cloud:0x35415c},
 {h:24, top:0x0a1626,hor:0x16263c,sea:0x101e2c,sun:0xaebfd8,sunI:0.34,amb:0x2a3a52,fog:0x16263c,fogD:0.0060,night:1,   cloud:0x27324a}
];
const SK={top:new C3(),hor:new C3(),sea:new C3(),sun:new C3(),amb:new C3(),fog:new C3(),cloud:new C3(),fogD:0,night:0,sunI:0};
const _tmp=new C3();
function sampleKey(h){
  let i=0;while(i<KEY.length-2&&h>KEY[i+1].h)i++;
  const a=KEY[i],b=KEY[i+1],t=clamp((h-a.h)/(b.h-a.h||1),0,1);
  const set=(dst,ka,kb)=>{dst.setHex(ka);_tmp.setHex(kb);dst.lerp(_tmp,t);};
  set(SK.top,a.top,b.top);set(SK.hor,a.hor,b.hor);set(SK.sea,a.sea,b.sea);
  set(SK.sun,a.sun,b.sun);set(SK.amb,a.amb,b.amb);set(SK.fog,a.fog,b.fog);set(SK.cloud,a.cloud,b.cloud);
  SK.fogD=lerp(a.fogD,b.fogD,t);SK.night=lerp(a.night,b.night,t);SK.sunI=lerp(a.sunI,b.sunI,t);
}
const dirTmp=new V3();
function applyHour(h){
  sampleKey(h);
  const isDay=h>5.2&&h<19.6;
  if(isDay){
    const a=(h-6)/12*Math.PI;
    dirTmp.set(Math.cos(a),Math.max(0.05,Math.sin(a)),-0.25+0.55*Math.sin(a));
  }else{
    const hh=(h<12?h+24:h)-18, a=hh/12*Math.PI;
    dirTmp.set(Math.cos(a),clamp(Math.sin(a)*0.9+0.3,0.18,0.95),-0.3+0.5*Math.sin(a));
  }
  dirTmp.normalize();
  sun.position.copy(dirTmp).multiplyScalar(280);
  sun.color.copy(SK.sun);sun.intensity=0.16+SK.sunI*0.95;
  hemi.color.copy(SK.hor);hemi.groundColor.copy(SK.sea);hemi.intensity=0.30+0.4*(1-SK.night);
  amb.intensity=0.22+0.16*SK.night;
  scene.fog.color.copy(SK.fog);
  scene.fog.density=SK.fogD*(state.mist?1.75:1);
  skyU.uTop.value.copy(SK.top);skyU.uHor.value.copy(SK.hor);skyU.uSea.value.copy(SK.sea);
  skyU.uSunDir.value.copy(dirTmp);skyU.uSunCol.value.copy(SK.sun);skyU.uNight.value=SK.night;
  const e=lerp(0.42,1.0,SK.night)*(state.lanterns?1:0.35);
  matEmis.color.setRGB(e,e,e);
  matCloud.color.copy(SK.cloud);
  farSea.material.color.copy(SK.sea);
  lampLights.forEach(L=>L.intensity=(state.lanterns?SK.night*0.95:0));
  shipLamp.intensity=(state.lanterns?SK.night*0.5:0);
  beamMat.opacity=SK.night*0.13;beamMat2.opacity=SK.night*0.09;
  glows.forEach(g=>{g.sp.material.opacity=(state.lanterns?SK.night:0.02)*0.9;});
}

/* ============ camera controls ============ */
const views={
  roadstead:{r:168,th:0.86,ph:1.02,t:[0,13,4],name:'Roadstead'},
  quay:     {r:52, th:1.28,ph:1.16,t:[-16,7,12],name:'Quay steps'},
  light:    {r:78, th:1.02,ph:0.92,t:[44,26,36],name:'Point light'},
  mast:     {r:38, th:0.60,ph:1.24,t:[0,26,12],name:'Masthead'},
  wall:     {r:64, th:0.88,ph:1.22,t:[-14,7,36],name:'Breakwater'},
  admiralty:{r:215,th:0.46,ph:0.44,t:[-4,8,10],name:'Admiralty view'}
};
const cam={r:330,th:0.9,ph:0.74,tgt:new V3(0,13,4),tr:168,tth:0.86,tph:1.02,ttgt:new V3(0,13,4)};
let lastInput=performance.now(),dragging=false,panning=false,lx=0,ly=0,tween=0;
const pointers=new Map();let pinch=0;

canvas.addEventListener('pointerdown',e=>{
  pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
  dragging=true;panning=(e.button===2||e.button===1||e.shiftKey);
  lx=e.clientX;ly=e.clientY;lastInput=performance.now();
  canvas.setPointerCapture(e.pointerId);
  tween=0;
});
window.addEventListener('pointermove',e=>{
  if(pointers.has(e.pointerId))pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
  if(pointers.size>=2){
    const p=[...pointers.values()];
    const d=Math.hypot(p[0].x-p[1].x,p[0].y-p[1].y);
    if(pinch)cam.tr=clamp(cam.tr*Math.exp((pinch-d)*0.004),24,360);
    pinch=d;lastInput=performance.now();return;
  }
  if(!dragging){hover(e);return;}
  const dx=e.clientX-lx,dy=e.clientY-ly;lx=e.clientX;ly=e.clientY;lastInput=performance.now();
  if(panning){
    const s=cam.r*0.0014;
    const right=new V3(Math.cos(cam.th),0,-Math.sin(cam.th));
    cam.tgt.addScaledVector(right,-dx*s);cam.tgt.y=clamp(cam.tgt.y+dy*s*0.9,2,42);
    cam.tgt.x=clamp(cam.tgt.x,-130,130);cam.tgt.z=clamp(cam.tgt.z,-130,130);
  }else{
    cam.tth-=dx*0.0052;cam.tph=clamp(cam.tph-dy*0.0042,0.16,1.34);
  }
});
function endPointer(e){pointers.delete(e.pointerId);if(pointers.size<2)pinch=0;if(!pointers.size)dragging=false;
  if(!dragging&&!panning&&moved<6)doClick(e);}
window.addEventListener('pointerup',endPointer);
window.addEventListener('pointercancel',endPointer);
let moved=0;
canvas.addEventListener('pointerdown',()=>{moved=0;});
window.addEventListener('pointermove',e=>{if(dragging)moved+=Math.abs(e.movementX||0)+Math.abs(e.movementY||0);});
canvas.addEventListener('wheel',e=>{e.preventDefault();
  cam.tr=clamp(cam.tr*Math.exp(e.deltaY*0.0011),24,360);lastInput=performance.now();tween=0;},{passive:false});
canvas.addEventListener('contextmenu',e=>e.preventDefault());

const ray=new THREE.Raycaster(),ndc=new THREE.Vector2();
const PROXIES=[];
function proxy(x,y,z,sx,sy,sz,info,parent){
  const m=new THREE.Mesh(new THREE.BoxGeometry(sx,sy,sz),new THREE.MeshBasicMaterial({visible:false}));
  m.position.set(x,y,z);m.userData=info;(parent||scene).add(m);PROXIES.push(m);return m;
}
proxy(0,17,0,26,44,40,{title:'Meridian',sub:'Barque · three masts · 214 tons',
  entry:'Barque Meridian inspected — sheets to the fore',place:'Roadstead'},shipG);
proxy(44,30,36,20,42,20,{title:'Point Light',sub:'Fixed white · 24 miles',
  entry:'Town light exhibited from the point',place:'The Point'});
proxy(-36,11,10,34,14,12,{title:'Quay Warehouse',sub:'Harbor & Co · consignee',
  entry:'Bills of lading made out to Harbor & Co',place:'Old Quay'});
proxy(-54,26,-42,20,26,16,{title:"St. Clement's",sub:'Landmark tower',
  entry:'Watch set by the church bell',place:'Upper Town'});
proxy(-58,20,-22,14,18,14,{title:'The Mill',sub:'Sails turning to the breeze',
  entry:'Mill sails turning — wind holds SSW',place:'Town Hill'});
proxy(-20,12,13,8,12,12,{title:'Quay Crane',sub:'Tackle for casks and cargo',
  entry:'Cask of indigo swung ashore by the crane',place:'Old Quay'});
proxy(-14,6,38,46,9,10,{title:'The Old Breakwater',sub:'Rubble wall, built 1704',
  entry:'Spray over the breakwater; ebb making hard',place:'The Narrows'});
proxy(-9,4,13,8,7,8,{title:'Slipway',sub:'Where the boats lie',
  entry:'Pilot put off from the slipway',place:'Old Quay'});
proxy(-40,14,-34,46,22,40,{title:'The Upper Town',sub:'Plaster, slate and salt wind',
  entry:'Town counted quiet; all hands on the wall',place:'Upper Town'});

const tip=document.getElementById('tip'),tipB=tip.querySelector('b'),tipS=tip.querySelector('s');
let hovered=null;
const hl=new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(1,1,1)),
  new THREE.LineBasicMaterial({color:0xe6a94f,transparent:true,opacity:0}));
scene.add(hl);let hlLife=0,hlObj=null;

function pick(e){
  ndc.x=(e.clientX/innerWidth)*2-1;ndc.y=-(e.clientY/innerHeight)*2+1;
  ray.setFromCamera(ndc,camera);
  const hits=ray.intersectObjects(PROXIES,false);
  if(!hits.length)return null;
  let best=hits[0],bv=1e18;
  hits.forEach(h=>{const s=h.object.geometry.parameters,v=s.width*s.height*s.depth;
    if(v<bv){bv=v;best=h;}});
  return best.object;
}
function hover(e){
  const o=pick(e);
  if(o!==hovered){
    hovered=o;
    if(o){canvas.classList.add('pick');tipB.textContent=o.userData.title;tipS.textContent=o.userData.sub;tip.classList.add('on');}
    else{canvas.classList.remove('pick');tip.classList.remove('on');}
  }
}
function doClick(e){
  const o=pick(e);
  if(!o)return;
  addLog(o.userData.entry,o.userData.place);
  hlObj=o;hlLife=1;
  hl.scale.set(o.geometry.parameters.width,o.geometry.parameters.height,o.geometry.parameters.depth);
}

/* ============ log / ui ============ */
const logList=document.getElementById('logList');
function fmt(h){const hh=Math.floor(h)%24,mm=Math.floor((h-Math.floor(h))*60);
  return String(hh).padStart(2,'0')+':'+String(mm).padStart(2,'0');}
function addLog(text,place,fresh){
  const li=document.createElement('li');
  li.innerHTML='<span class="t">'+fmt(hour)+'</span><span class="e">'+text+'</span><span class="p">'+place+'</span>';
  li.style.animationDelay='0s';
  if(fresh)li.classList.add('fresh');
  logList.insertBefore(li,logList.firstChild);
  while(logList.children.length>7)logList.removeChild(logList.lastChild);
}
[
 ['Ebb makes through the narrows','The Bar'],
 ['Town light extinguished','The Point'],
 ['Pilot boats off the bar','Outside'],
 ['Barque Meridian in from Sevilla','Roadstead'],
 ['She is anchored; sheets to the fore','Broadside'],
 ['Casks of indigo swelled ashore','Old Quay']
].forEach((r,i)=>{
  const li=document.createElement('li');
  li.innerHTML='<span class="t">'+fmt(4.2+i*0.42)+'</span><span class="e">'+r[0]+'</span><span class="p">'+r[1]+'</span>';
  li.style.animationDelay=(0.35+i*0.09)+'s';
  logList.appendChild(li);
});

const state={sails:true,drift:true,mist:false,lanterns:true};
let hour=6.6;
const hourSlider=document.getElementById('hour');
document.querySelectorAll('[data-view]').forEach(b=>b.addEventListener('click',()=>{
  document.querySelectorAll('[data-view]').forEach(x=>x.classList.remove('on'));
  b.classList.add('on');
  const v=views[b.dataset.view];
  cam.tr=v.r;cam.tth=v.th;cam.tph=v.ph;cam.ttgt.set(v.t[0],v.t[1],v.t[2]);
  tween=1;lastInput=performance.now();
  document.getElementById('viewName').textContent=v.name;
  addLog('Viewpoint shifted to '+v.name.toLowerCase(),'Chart');
}));
document.querySelectorAll('[data-toggle]').forEach(b=>b.addEventListener('click',()=>{
  const k=b.dataset.toggle;state[k]=!state[k];b.classList.toggle('on',state[k]);
  if(k==='sails'){
    const g=buildSailGeo(state.sails);
    sailMesh.geometry.dispose();sailMesh.geometry=g;sailMesh.castShadow=true;
    addLog(state.sails?'Clothing set to the topsails':'Curtained — sails furled along the yards','Meridian');
  }
  if(k==='mist')scene.fog.density=SK.fogD*(state.mist?1.75:1);
}));
document.querySelectorAll('[data-hour]').forEach(b=>b.addEventListener('click',()=>{
  hour=parseFloat(b.dataset.hour);hourSlider.value=hour;applyHour(hour);
  addLog('Sounding taken at '+fmt(hour),'Hour');
}));
hourSlider.addEventListener('input',()=>{hour=parseFloat(hourSlider.value);state.drift=false;
  document.querySelector('[data-toggle="drift"]').classList.remove('on');applyHour(hour);});
addEventListener('keydown',e=>{
  const kk=e.key.toLowerCase();
  if(kk==='h')document.getElementById('ui').classList.toggle('hide');
  if(kk==='s')document.querySelector('[data-toggle="sails"]').click();
  const idx=['1','2','3','4','5','6'].indexOf(e.key);
  if(idx>=0)document.querySelectorAll('[data-view]')[idx].click();
});

const hVox=document.getElementById('hVox'),hFac=document.getElementById('hFac'),hDraw=document.getElementById('hDraw'),
      hBear=document.getElementById('hBear'),hRan=document.getElementById('hRan'),clockEl=document.getElementById('clock'),
      hourBig=document.getElementById('hourBig'),phaseEl=document.getElementById('phase'),
      tideBar=document.getElementById('tideBar'),tideVal=document.getElementById('tideVal'),
      roseArrow=document.getElementById('roseArrow'),windVal=document.getElementById('windVal'),
      loadMsg=document.getElementById('loadMsg');
hVox.textContent=voxTotal.toLocaleString();
hFac.textContent=facTotal.toLocaleString();

function phaseName(h){
  if(h<5)return'Watch · the glass is out';
  if(h<7)return'Morning tide making';
  if(h<11)return'Ebb runs fair to sea';
  if(h<15)return'Midday · flat calm';
  if(h<17.6)return'Tide turns at the bar';
  if(h<19.6)return'Golden · light off the water';
  if(h<21)return'Light falling';
  return'Watch · lanterns abroad';
}

/* ============ animation ============ */
const ANIM={};
let T=0,last=performance.now(),frameN=0;
applyHour(hour);

function tick(now){
  const dt=Math.min(0.05,(now-last)/1000);last=now;T+=dt;frameN++;

  if(state.drift){hour=(hour+dt*0.028)%24;hourSlider.value=hour;}
  applyHour(hour);

  const tide=Math.sin(T*0.13)*0.85+Math.sin(T*0.047)*0.35;

  mats.forEach(m=>{
    const u=m.uniforms;
    u.uTime.value=T;u.uBase.value=tide;
    u.uSunDir.value.copy(dirTmp);u.uSunCol.value.copy(SK.sun);
    u.uSunInt.value=0.10+SK.sunI*0.95;
    u.uAmbCol.value.copy(SK.amb);u.uSkyCol.value.copy(SK.hor);
    u.uDeep.value.copy(SK.sea);
    u.uShal.value.copy(SK.sea).lerp(new C3(0x62a8a0),0.55);
    u.uFogCol.value.copy(SK.fog);u.uFogD.value=scene.fog.density;
    u.uShip.value.copy(shipG.position);
  });

  // ship rides the swell
  const swell=0.42;
  shipG.position.y=tide+waveCPU(shipG.position.x,shipG.position.z,T)*swell;
  shipG.rotation.z=0.05+Math.sin(T*0.55)*0.032;
  shipG.rotation.x=Math.sin(T*0.41)*0.022;
  shipG.rotation.y=0.45+Math.sin(T*0.128)*0.05;
  flagMesh.rotation.y=Math.sin(T*2.2)*0.14;
  flagMesh.rotation.z=Math.sin(T*1.6)*0.06;
  shipGlowA.position.copy(shipLamp.position);shipGlowB.position.copy(shipLamp.position);

  // lighthouse sweep
  beamG.rotation.y+=dt*0.42;
  beamG.rotation.x=-0.05;
  const flick=0.9+0.1*Math.sin(T*9.0);
  glows.forEach((g,i)=>{g.sp.scale.setScalar(g.s*flick);});

  // buoys, boats
  buoy1.position.y=tide+waveCPU(14,26,T)*0.85;buoy1.rotation.x=Math.sin(T*0.9)*0.12;
  buoy2.position.y=tide+waveCPU(20,44,T)*0.95;
  skiff.position.set(30, tide+waveCPU(30,20,T)*0.8, 20+Math.sin(T*0.11)*14);
  skiff.rotation.y=0.6+Math.sin(T*0.11)*0.3;skiff.rotation.z=Math.sin(T*0.8)*0.06;
  const s=0.5-0.5*Math.cos(T*0.16);
  const A=[-8,13],B=[-9,1.5];
  rowboat.position.set(lerp(A[0],B[0],s), tide+waveCPU(A[0],lerp(A[1],B[1],T?lerp(A[1],B[1],s):0),T)*0.5, lerp(A[1],B[1],s));
  rowboat.rotation.y=lerp(-0.4,0.5,s)+Math.sin(T*0.9)*0.08;
  rowboat.rotation.z=Math.sin(T*1.1)*0.08;

  // distant vessel working in
  const fp=(T*0.012)%1;
  farShip.position.set(lerp(150,26,fp),tide+waveCPU(lerp(150,26,fp),lerp(120,42,fp),T)*0.9,lerp(120,42,fp));
  farShip.rotation.y=lerp(-0.9,-0.4,fp);

  // gulls
  gulls.forEach(g=>{
    const d=g.userData;d.a+=dt*d.s*0.35;
    g.position.set(d.cx+Math.cos(d.a)*d.r, d.y+Math.sin(T*0.8+d.a)*2.6, d.cz+Math.sin(d.a)*d.r);
    g.rotation.y=-d.a+Math.PI/2;
    const f=Math.sin(T*7+d.a*3);
    d.wl.rotation.z=f*0.55;d.wr.rotation.z=-f*0.55;
  });

  // windmill
  if(ANIM.mill)ANIM.mill.rotation.z+=dt*0.55;

  // clouds drift
  clouds.forEach(c=>{c.m.position.x+=dt*c.s*1.6;if(c.m.position.x>320)c.m.position.x=-320;});

  // smoke
  SMOKE.forEach(set=>{
    set.puffs.forEach(p=>{
      p.t+=dt*0.5*p.s;
      if(p.t>1)p.t=0;
      const k=p.t;
      p.m.position.set(set.x+Math.sin(k*4+set.x)*1.6+k*2.2, set.y+k*9, set.z+k*1.4+Math.cos(k*3)*1.2);
      const sz=0.7+k*2.6;p.m.scale.setScalar(sz);
      p.m.material.color.copy(SK.cloud);
      p.m.material.opacity=(1-k)*0.42;
    });
  });

  // highlight pulse
  if(hlLife>0){
    hlLife=Math.max(0,hlLife-dt*0.42);
    if(hlObj){hlObj.getWorldPosition(hl.position);}
    hl.material.opacity=hlLife*0.85;
    const k=1+ (1-hlLife)*0.06;hl.scale.multiplyScalar(1);
    hl.visible=hlLife>0;
  } else hl.visible=false;

  // camera
  if(tween>0)tween=Math.max(0,tween-dt*0.8);
  if(now-lastInput>7000)cam.tth+=dt*0.028;
  const kk=Math.min(1,dt*(tween>0?2.6:6));
  cam.r=lerp(cam.r,cam.tr,kk);cam.th=lerp(cam.th,cam.tth,kk);cam.ph=lerp(cam.ph,cam.tph,kk);
  cam.tgt.lerp(cam.ttgt,kk);
  const sp=Math.sin(cam.ph);
  camera.position.set(cam.tgt.x+cam.r*sp*Math.sin(cam.th), cam.tgt.y+cam.r*Math.cos(cam.ph), cam.tgt.z+cam.r*sp*Math.cos(cam.th));
  camera.lookAt(cam.tgt);
  sky.position.copy(camera.position);

  if(hovered){
    const p=new V3();hovered.getWorldPosition(p);p.y+=hovered.userData.title==='Meridian'?24:6;
    p.project(camera);
    if(p.z<1){tip.style.left=((p.x*0.5+0.5)*innerWidth)+'px';tip.style.top=((-p.y*0.5+0.5)*innerHeight)+'px';}
  }

  if(frameN%6===0){
    clockEl.textContent=fmt(hour);hourBig.textContent=fmt(hour);phaseEl.textContent=phaseName(hour);
    tideBar.style.width=(((tide+1.2)/2.4)*100).toFixed(1)+'%';
    tideVal.textContent=(tide>=0?'+':'')+tide.toFixed(2)+' m';
    const bear=Math.round(((cam.th*180/Math.PI)%360+360)%360);
    hBear.textContent=String(bear).padStart(3,'0')+'°';
    hRan.textContent=Math.round(cam.r)+' u';
    hDraw.textContent=renderer.info.render.calls;
    roseArrow.setAttribute('transform','rotate('+(200+Math.sin(T*0.09)*22)+' 20 20)');
    windVal.textContent=(SK.night>0.5?'SSW ':'Ssw ')+(6+Math.round(4*Math.abs(Math.sin(T*0.13))))+' kt';
  }

  renderer.render(scene,camera);
  if(frameN===2){
    const l=document.getElementById('load');l.classList.add('gone');
    setTimeout(()=>l.remove(),1000);
  }
  requestAnimationFrame(tick);
}
requestAnimationFrame(tick);

addEventListener('resize',()=>{
  camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();
  renderer.setSize(innerWidth,innerHeight);
});
})();
</script>
</body>
</html>
```

A few things worth poking at:

- **Hour slider / chips** — the sun, sky gradient, fog density, water tint, window brightness, lighthouse beam and lantern glows all re-interpolate along a nine-key chart, so 05:30 and 22:00 are genuinely different harbours.
- **Sails set / curtained** rebuilds the canvas geometry: full billowed courses, topsails, a jib and spanker, or bundles along the yards.
- **Tide** runs continuously — the sea grid's baseline moves, and the *Meridian* rides it while she rolls and swings at anchor.
- **Click** the ship, the warehouse (its sign is painted cube-by-cube), the mill, the breakwater: each writes a line into the watch log and draws an ochre bracket around itself.