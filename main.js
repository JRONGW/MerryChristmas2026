import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const container=document.querySelector('#viewport');
const loading=document.querySelector('#loading');
const $=id=>document.getElementById(id);
const scene=new THREE.Scene();scene.background=new THREE.Color(0xffffff);
const camera=new THREE.OrthographicCamera(-10,10,10,-10,.1,150);
let renderer;
try{renderer=new THREE.WebGLRenderer({antialias:true,alpha:false});}catch(error){loading.textContent='WEBGL UNAVAILABLE · CONCEPT IMAGE SHOWN';throw error;}
renderer.setPixelRatio(Math.min(window.devicePixelRatio,2));renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.18;renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;
container.appendChild(renderer.domElement);renderer.domElement.setAttribute('aria-label','Interactive 3D tropical Christmas coast. Drag to rotate.');
const controls=new OrbitControls(camera,renderer.domElement);controls.enableDamping=true;controls.dampingFactor=.075;controls.enablePan=false;controls.minZoom=.65;controls.maxZoom=3;controls.maxPolarAngle=Math.PI*.48;controls.minPolarAngle=.08;controls.autoRotateSpeed=.65;
const target=new THREE.Vector3(0,.48,0);function reset(){controls.target.copy(target);camera.position.copy(target).add(new THREE.Vector3(14,14,14));camera.zoom=1;camera.updateProjectionMatrix();controls.update();}reset();
controls.autoRotate=true;
const hemi=new THREE.HemisphereLight(0xf8fbff,0xc6b69e,2.25);scene.add(hemi);
const key=new THREE.DirectionalLight(0xfff3dc,3.0);key.position.set(-7,13,7);key.castShadow=true;key.shadow.mapSize.set(2048,2048);Object.assign(key.shadow.camera,{left:-10,right:10,top:10,bottom:-10,near:.5,far:32});key.shadow.normalBias=.035;key.shadow.bias=-.0001;key.shadow.radius=3;scene.add(key);
const fill=new THREE.DirectionalLight(0xe4f6ff,.65);fill.position.set(9,6,-7);scene.add(fill);
const ground=new THREE.Mesh(new THREE.PlaneGeometry(80,80),new THREE.ShadowMaterial({opacity:.13}));ground.rotation.x=-Math.PI/2;ground.position.y=-.711;ground.receiveShadow=true;scene.add(ground);
let mixer,waterMap,waterMesh,model,playing=!window.matchMedia('(prefers-reduced-motion: reduce)').matches, elapsed=0;
const clock=new THREE.Clock();
function resize(){const w=container.clientWidth||1,h=container.clientHeight||1;const ratio=w/h;const halfH=Math.max(7.25,10.5/ratio);camera.left=-halfH*ratio;camera.right=halfH*ratio;camera.top=halfH;camera.bottom=-halfH;camera.updateProjectionMatrix();renderer.setSize(w,h,false);}
new ResizeObserver(resize).observe(container);resize();
const loader=new GLTFLoader();
loader.load('./assets/christmas-coast.glb',gltf=>{
  model=gltf.scene;scene.add(model);
  model.traverse(o=>{if(!o.isMesh)return;const name=o.material?.name||'';const liquid=name.includes('lagoon surface')||name.includes('Water cutaway')||name.includes('Sea foam');o.castShadow=!liquid;o.receiveShadow=!name.includes('Water cutaway');if(name.includes('lagoon surface')){waterMesh=o;waterMap=o.material.map;if(waterMap){waterMap.wrapS=waterMap.wrapT=THREE.RepeatWrapping;waterMap.anisotropy=Math.min(renderer.capabilities.getMaxAnisotropy(),8);}o.material.depthWrite=false;o.renderOrder=2;}if(name.includes('Water cutaway')){o.material.depthWrite=false;o.renderOrder=1;}});
  if(gltf.animations.length){mixer=new THREE.AnimationMixer(model);mixer.clipAction(gltf.animations[0]).play();}
  document.body.classList.add('ready');updatePlay();
},event=>{if(event.total)loading.textContent=`LOADING 3D SCENARIO · ${Math.round(event.loaded/event.total*100)}%`;},error=>{console.error(error);loading.textContent='MODEL NOT LOADED · OPEN USING A LOCAL HTTP SERVER';});
function updatePlay(){$('play').setAttribute('aria-pressed',String(playing));$('play').innerHTML=playing?'Ⅱ <span>PAUSE</span>':'▶ <span>PLAY</span>';}
$('play').addEventListener('click',()=>{playing=!playing;updatePlay();});updatePlay();
$('rotate').addEventListener('click',()=>{controls.autoRotate=!controls.autoRotate;$('rotate').setAttribute('aria-pressed',String(controls.autoRotate));});
$('reset').addEventListener('click',()=>{controls.autoRotate=false;$('rotate').setAttribute('aria-pressed','false');reset();});
function zoom(amount){camera.zoom=THREE.MathUtils.clamp(camera.zoom*amount,controls.minZoom,controls.maxZoom);camera.updateProjectionMatrix();}
$('zoomIn').addEventListener('click',()=>zoom(1.18));$('zoomOut').addEventListener('click',()=>zoom(1/1.18));
renderer.setAnimationLoop(()=>{const dt=Math.min(clock.getDelta(),.05);if(playing){elapsed+=dt;mixer?.update(dt);if(waterMap){waterMap.offset.set(elapsed*.018,elapsed*.010);waterMap.rotation=.017*Math.sin(elapsed*.7);}if(waterMesh)waterMesh.position.y=.006*Math.sin(elapsed*1.7);}controls.update(dt);renderer.render(scene,camera);});
