Here's a complete single-file version — paste it into an `.html` file and open it in Chrome:```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>A Sailing Ship Calling at a Harbor — Voxel Scene</title>
<style>
  body { margin: 0; overflow: hidden; font-family: Arial, sans-serif; background: #8fd4e8; }
  #ui {
    position: absolute; top: 16px; left: 16px; z-index: 10;
    background: rgba(255,255,255,0.85); border-radius: 10px;
    padding: 12px 16px; pointer-events: none;
    box-shadow: 0 4px 18px rgba(0,0,0,0.2);
  }
  #ui h1 { margin: 0; font-size: 20px; color: #173b5e; }
  #ui p { margin: 6px 0 0; font-size: 13px; color: #444; }
  #hint {
    position: absolute; bottom: 14px; left: 50%; transform: translateX(-50%);
    z-index: 10; background: rgba(0,0,0,0.55); color: white;
    padding: 8px 14px; border-radius: 20px; font-size: 13px; pointer-events: none;
  }
</style>
</head>
<body>
<div id="ui">
  <h1>⚓ A Sailing Ship Calling at a Harbor</h1>
  <p>Voxel harbor, ship, lighthouse &amp; animated water</p>
</div>
<div id="hint">Drag to orbit &nbsp;•&nbsp; Scroll to zoom &nbsp;•&nbsp; Right-drag to pan</div>

<script type="module">
import * as THREE from 'https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js';
import { OrbitControls } from 'https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/controls/OrbitControls.js';

// ---------- Scene ----------
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x8fd4e8);
scene.fog = new THREE.Fog(0x8fd4e8, 70, 130);

const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 200);
camera.position.set(30, 24, 30);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 3, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.05;
controls.minDistance = 10;
controls.maxDistance = 80;
controls.maxPolarAngle = Math.PI * 0.49;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.6;
controls.addEventListener('start', () => controls.autoRotate = false);

// ---------- Lights ----------
scene.add(new THREE.HemisphereLight(0xbfefff, 0x5a7a4a, 0.9));
const sun = new THREE.DirectionalLight(0xfff2cc, 1.6);
sun.position.set(20, 35, 12);
sun.castShadow = true;
sun.shadow.camera.left = -45; sun.shadow.camera.right = 45;
sun.shadow.camera.top = 45; sun.shadow.camera.bottom = -45;
sun.shadow.mapSize.set(2048, 2048);
scene.add(sun);

// ---------- Voxel storage ----------
const voxelMap = new Map();      // static voxels
const waterData = [];            // animated water voxels

function vox(x, y, z, color) { voxelMap.set(`${x},${y},${z}`, { x, y, z, color }); }
function fillBox(x0, x1, y0, y1, z0, z1, color) {
  for (let x = x0; x <= x1; x++)
    for (let y = y0; y <= y1; y++)
      for (let z = z0; z <= z1; z++) vox(x, y, z, color);
}
function lineVox(x0, y0, z0, x1, y1, z1, color) {
  const steps = Math.max(Math.abs(x1-x0), Math.abs(y1-y0), Math.abs(z1-z0));
  for (let i = 0; i <= steps; i++) {
    vox(Math.round(x0 + (x1-x0)*i/steps),
        Math.round(y0 + (y1-y0)*i/steps),
        Math.round(z0 + (z1-z0)*i/steps), color);
  }
}

const SHIP_X = 7, SHIP_Z = -4;
const hullWidths = { '-10':2, '-9':3, '-8':4, '-7':5, '-6':6, '-5':6, '-4':6, '-3':6,
  '-2':6, '-1':6, '0':6, '1':6, '2':6, '3':6, '4':6, '5':5, '6':4, '7':3, '8':2, '9':1, '10':1 };
function hullRange(dz) {
  const w = hullWidths[dz];
  const left = SHIP_X - Math.floor(w / 2);
  return [left, left + w - 1, w];
}

// ---------- Water ----------
function buildWater() {
  for (let x = -32; x <= 11; x++) {
    for (let z = -24; z <= 7; z++) {
      vox(x, -1, z, '#1c4f78'); // deep water
      let inHull = false;
      for (let dz = -10; dz <= 10; dz++) {
        if (z === SHIP_Z + dz) {
          const [l, r] = hullRange(dz);
          if (x >= l && x <= r) inHull = true;
        }
      }
      if (inHull) continue;
      if (x >= -29 && x <= -27 && z >= -21 && z <= -19) continue; // island
      let color = (x + z) % 4 === 0 ? '#3da9d9' : (x + z) % 7 === 0 ? '#2780b8' : '#2f8fc7';
      if ((x + z) % 11 === 0) color = '#eaf6ff';
      waterData.push({ x, y: 0, z, color });
    }
  }
  // foam around the hull
  for (let dz = -10; dz <= 10; dz += 3) {
    const [l, r] = hullRange(dz);
    const z = SHIP_Z + dz;
    waterData.push({ x: l - 1, y: 0.25, z, color: '#ffffff' });
    waterData.push({ x: r + 1, y: 0.25, z, color: '#ffffff' });
  }
  for (let z = -22; z <= 22; z += 5) waterData.push({ x: 11, y: 0.25, z, color: '#ffffff' });
}

// ---------- Land ----------
function buildLand() {
  for (let x = 13; x <= 32; x++) for (let z = -24; z <= 24; z++) {
    vox(x, 0, z, '#7a5f3d');
    vox(x, 1, z, ((x*3 + z*5) % 7 === 0) ? '#6aa84f' : ((x+z)%3===0 ? '#e2cf9a' : '#d6c184'));
  }
  for (let x = -32; x <= 12; x++) for (let z = 9; z <= 24; z++) {
    vox(x, 0, z, '#7a5f3d');
    vox(x, 1, z, ((x+z)%4===0) ? '#6aa84f' : '#d6c184');
  }
  // roads
  for (let z = -24; z <= 24; z++) { vox(16,1,z,'#9b9b9b'); vox(17,1,z,'#8f8f8f'); }
  for (let x = -32; x <= 12; x++) { vox(x,1,16,'#9b9b9b'); vox(x,1,17,'#8f8f8f'); }
  // quay
  for (let z = -24; z <= 24; z++) { vox(12,0,z,'#6f777f'); vox(12,1,z,'#aab3bd'); vox(13,1,z,'#8f98a3'); }
  for (let z = -22; z <= 22; z += 4) { vox(12,2,z,'#4a331c'); vox(12,3,z,'#4a331c'); }
  // hills
  fillBox(-31,-28,2,2,22,23,'#5a9a4a');
  fillBox(-30,-29,3,3,22,23,'#4a8a3f');
}

function buildIsland() {
  fillBox(-29,-27,0,1,-21,-19,'#d6c184');
  fillBox(-29,-27,1,1,-21,-19,'#7aa95c');
  buildTree(-28,-20);
}

// ---------- Helpers for props ----------
function buildTree(x, z) {
  vox(x,2,z,'#5a3a1e'); vox(x,3,z,'#5a3a1e'); vox(x,4,z,'#5a3a1e');
  for (let dx=-1; dx<=1; dx++) for (let dz=-1; dz<=1; dz++) vox(x+dx,5,z+dz,'#3f8f3f');
  for (let dx=-1; dx<=1; dx++) for (let dz=-1; dz<=1; dz++) vox(x+dx,6,z+dz, (dx===0&&dz===0)?'#5ab54e':'#3f8f3f');
  vox(x,7,z,'#5ab54e'); vox(x-1,7,z,'#4aa94e'); vox(x+1,7,z,'#4aa94e');
}
function buildHouse(x0, z0, w, d, h, wall, roof) {
  for (let x=x0; x<=x0+w-1; x++) for (let z=z0; z<=z0+d-1; z++)
    for (let y=2; y<=2+h-1; y++) vox(x,y,z,wall);
  for (let x=x0+1; x<=x0+w-2; x+=2) {
    vox(x,3,z0,'#ffd95e');
    if (h >= 4) vox(x,4,z0,'#3a6ea5');
  }
  vox(x0 + Math.floor(w/2), 2, z0, '#5a3a1e');
  for (let level=0; level<3; level++) {
    const xA=x0+level, xB=x0+w-1-level, zA=z0+level, zB=z0+d-1-level;
    if (xA > xB || zA > zB) break;
    for (let x=xA; x<=xB; x++) for (let z=zA; z<=zB; z++) vox(x, 2+h+level, z, roof);
  }
  vox(x0+1, 2+h+1, z0+1, '#8a8a8a');
  vox(x0+1, 2+h+2, z0+1, '#5a5a5a');
}
function buildLighthouse() {
  fillBox(27,29,2,2,17,19,'#8f98a3');
  for (let y=3; y<=8; y++) for (let x=27; x<=29; x++) for (let z=17; z<=19; z++)
    vox(x,y,z, (y>=5 && y<=6) ? '#d72626' : '#f7f3e8');
  fillBox(27,29,9,9,17,19,'#d72626');
  fillBox(27,29,10,10,17,19,'#2f2f2f');
  vox(28,10,18,'#ffe95e');
  fillBox(27,29,11,11,17,19,'#222222');
  vox(28,12,18,'#222222');
}
function buildCrate(x, z) { fillBox(x,x+1,2,3,z,z+1,'#a67c3a'); fillBox(x,x+1,4,4,z,z+1,'#8a6a2e'); }
function buildBarrel(x, z) { fillBox(x,x+1,2,3,z,z+1,'#7a4a22'); fillBox(x,x+1,3,3,z,z+1,'#5a3315'); }
function buildPerson(x, z, shirt) { vox(x,2,z,shirt); vox(x,3,z,'#f2c89b'); }
function buildCloud(cx, cy, cz) {
  for (let dx=-3; dx<=3; dx++) for (let dz=-2; dz<=2; dz++) for (let dy=0; dy<=1; dy++) {
    if (dx*dx/9 + dz*dz/4 + dy*dy/2 <= 1.1) vox(cx+dx, cy+dy, cz+dz, dy===0 ? '#dfeef5' : '#ffffff');
  }
}

// ---------- Ship ----------
function buildShip() {
  // hull + deck
  for (let dz=-10; dz<=10; dz++) {
    const z = SHIP_Z + dz;
    const [left, right, w] = hullRange(dz);
    for (let x=left; x<=right; x++) {
      vox(x,0,z,'#3f2812');
      vox(x,1,z, (x===left || x===right) ? '#f3ead8' : '#6b4020');
      const deckL = w>=3 ? left+1 : left, deckR = w>=3 ? right-1 : right;
      if (x>=deckL && x<=deckR) vox(x,2,z, ((x+dz)%2===0) ? '#b37f42' : '#9e6c33');
    }
    if (w>=3) { vox(left,3,z,'#4a2e16'); vox(right,3,z,'#4a2e16'); }
    else vox(left,3,z,'#4a2e16');
  }
  // stern cabin
  fillBox(SHIP_X-2, SHIP_X+2, 3, 4, SHIP_Z-9, SHIP_Z-4, '#f7f3e8');
  for (let z=SHIP_Z-8; z<=SHIP_Z-5; z+=2) { vox(SHIP_X-2,4,z,'#2e6ea8'); vox(SHIP_X+2,4,z,'#2e6ea8'); }
  vox(SHIP_X-1,4,SHIP_Z-4,'#ffd95e'); vox(SHIP_X+1,4,SHIP_Z-4,'#ffd95e');
  fillBox(SHIP_X-2, SHIP_X+2, 5, 5, SHIP_Z-9, SHIP_Z-4, '#7a3a22');
  vox(SHIP_X,6,SHIP_Z-6,'#8a8a8a'); vox(SHIP_X,7,SHIP_Z-6,'#222222');

  // deck furniture
  fillBox(SHIP_X-1, SHIP_X, 3, 4, SHIP_Z+3, SHIP_Z+4, '#7a4a22');
  fillBox(SHIP_X-1, SHIP_X, 4, 4, SHIP_Z+3, SHIP_Z+4, '#5a3315');
  fillBox(SHIP_X+1, SHIP_X+2, 3, 4, SHIP_Z+4, SHIP_Z+5, '#a67c3a');

  // sails (masts drawn after, so they show through)
  for (let y=6; y<=12; y++) for (let z=SHIP_Z-4; z<=SHIP_Z+4; z++) vox(SHIP_X,y,z, ((y+z)%3===0)?'#e8e8e8':'#ffffff');
  for (let y=6; y<=11; y++) for (let z=SHIP_Z+7-3; z<=SHIP_Z+7+3; z++) vox(SHIP_X,y,z, ((y+z)%3===0)?'#e8e8e8':'#ffffff');
  for (let y=5; y<=10; y++) for (let z=SHIP_Z-7-3; z<=SHIP_Z-7+3; z++) vox(SHIP_X,y,z, ((y+z)%3===0)?'#e8e8e8':'#ffffff');
  lineVox(SHIP_X,13,SHIP_Z+7, SHIP_X,4,SHIP_Z+10, '#ffffff');
  lineVox(SHIP_X,12,SHIP_Z-7, SHIP_X,4,SHIP_Z-10, '#ffffff');

  // masts + yards
  const masts = [{dz:-7,h:12},{dz:0,h:16},{dz:7,h:14}];
  for (const m of masts) {
    const z = SHIP_Z + m.dz;
    for (let y=3; y<=m.h; y++) vox(SHIP_X,y,z,'#5a3a1e');
    [5,9,13].forEach(y => { if (y < m.h) for (let dx=-3; dx<=3; dx++) vox(SHIP_X+dx,y,z,'#5a3a1e'); });
  }

  // flags
  for (let dx=1; dx<=3; dx++) for (let y=16; y<=17; y++) vox(SHIP_X+dx,y,SHIP_Z,'#d72626');
  vox(SHIP_X,17,SHIP_Z,'#5a3a1e');
  for (let dx=1; dx<=2; dx++) vox(SHIP_X+dx,14,SHIP_Z+7,'#2e6ea8');

  // rigging
  lineVox(SHIP_X,16,SHIP_Z, SHIP_X,4,SHIP_Z+10, '#262626');
  lineVox(SHIP_X,16,SHIP_Z, SHIP_X,4,SHIP_Z-10, '#262626');
  lineVox(SHIP_X,14,SHIP_Z+7, SHIP_X,16,SHIP_Z, '#262626');
  lineVox(SHIP_X,12,SHIP_Z-7, SHIP_X,16,SHIP_Z, '#262626');
  lineVox(SHIP_X,16,SHIP_Z, SHIP_X-4,3,SHIP_Z, '#262626');
  lineVox(SHIP_X,16,SHIP_Z, SHIP_X+4,3,SHIP_Z, '#262626');

  // mooring ropes to the quay + lantern
  lineVox(SHIP_X+3,2,SHIP_Z-5, 12,2,SHIP_Z-5, '#7a6a4a');
  lineVox(SHIP_X+3,2,SHIP_Z+5, 12,2,SHIP_Z+5, '#7a6a4a');
  vox(SHIP_X,3,SHIP_Z+9,'#ffe95e'); vox(SHIP_X,4,SHIP_Z+9,'#222222');
}

// ---------- Build everything ----------
buildWater();
buildLand();
buildIsland();
buildShip();
buildHouse(19,-20,6,5,3,'#f5f0e6','#b03a2a');
buildHouse(26,-18,5,5,4,'#e8d9a8','#6b4020');
buildHouse(19,-8,6,4,3,'#f2e6c0','#5a6a7a');
buildHouse(26,-2,5,5,3,'#f7f3e8','#2e6ea8');
buildHouse(-12,11,6,4,3,'#f5f0e6','#b03a2a');
buildHouse(-2,11,5,4,4,'#e8d9a8','#6b4020');
buildHouse(4,11,6,4,3,'#f2e6c0','#5a6a7a');
buildHouse(22,10,5,4,3,'#f7f3e8','#7a4a3a');
buildLighthouse();
buildTree(20,20); buildTree(30,-8); buildTree(20,-12);
buildTree(-20,15); buildTree(-28,20); buildTree(10,20);
buildCrate(14,-12); buildCrate(14,2); buildCrate(15,7);
buildBarrel(15,-6); buildBarrel(15,11);
buildPerson(12,-10,'#d72626'); buildPerson(12,0,'#2e6ea8');
buildPerson(12,10,'#4aa94e'); buildPerson(15,5,'#ffd95e');
vox(-15,1,-10,'#d72626'); vox(-15,2,-10,'#ffffff'); // buoy
buildCloud(-15,19,-10); buildCloud(10,20,10);
buildCloud(20,18,-15); buildCloud(-25,20,15);

// ---------- Static voxels -> InstancedMesh ----------
const voxelArray = [...voxelMap.values()];
const geo = new THREE.BoxGeometry(0.96, 0.96, 0.96);
const dummy = new THREE.Object3D();

const staticMesh = new THREE.InstancedMesh(geo, new THREE.MeshLambertMaterial({ color: 0xffffff }), voxelArray.length);
voxelArray.forEach((v, i) => {
  dummy.position.set(v.x, v.y, v.z); dummy.updateMatrix();
  staticMesh.setMatrixAt(i, dummy.matrix);
  staticMesh.setColorAt(i, new THREE.Color(v.color));
});
staticMesh.instanceMatrix.needsUpdate = true;
if (staticMesh.instanceColor) staticMesh.instanceColor.needsUpdate = true;
staticMesh.castShadow = true; staticMesh.receiveShadow = true;
scene.add(staticMesh);

// ---------- Animated water ----------
const waterMesh = new THREE.InstancedMesh(geo, new THREE.MeshLambertMaterial({ color: 0xffffff }), waterData.length);
waterData.forEach((w, i) => {
  dummy.position.set(w.x, w.y, w.z); dummy.updateMatrix();
  waterMesh.setMatrixAt(i, dummy.matrix);
  waterMesh.setColorAt(i, new THREE.Color(w.color));
});
waterMesh.instanceMatrix.needsUpdate = true;
if (waterMesh.instanceColor) waterMesh.instanceColor.needsUpdate = true;
waterMesh.receiveShadow = true;
scene.add(waterMesh);

// ---------- Animate ----------
const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();
  for (let i = 0; i < waterData.length; i++) {
    const w = waterData[i];
    dummy.position.set(w.x, w.y + Math.sin(t*1.3 + w.x*0.45 + w.z*0.35)*0.12, w.z);
    dummy.updateMatrix();
    waterMesh.setMatrixAt(i, dummy.matrix);
  }
  waterMesh.instanceMatrix.needsUpdate = true;
  controls.update();
  renderer.render(scene, camera);
}
animate();

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});
</script>
</body>
</html>
```

