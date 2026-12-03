/* ===== KART RUSH DELUXE · VULCÃO COM MODELOS DO BLENDER =====
 As peças do Vulcão feitas em código (primitivas: cilindro, dodecaedro, cone, bolas) são trocadas pelos modelos
 esculpidos por código no Blender (blender/vulcao.py → modelos/vulcao/*.glb):
  · ilhas de colunas de basalto com borda de lava · rochas fraturadas · pontas de obsidiana (e estalactites do túnel)
  · crânio de T-rex com as janelas do crânio vazadas · demônio gigante (corpo, cabeça e mandíbula separados).
 Cada modelo foi feito para caber exatamente na caixa da primitiva antiga, então a troca é só de geometria e
 material: posição, giro e escala de cada peça continuam os mesmos (o Editor de Cenário e as colisões nem percebem).
 O demônio e o crânio ganham o modelo novo DENTRO do grupo antigo, então a animação (cabeça que segue os karts,
 boca que cospe fogo) continua igual. Sem os arquivos — ou abrindo o jogo direto do computador (file://) — fica tudo
 como antes. */
if(window.PHONE)throw new Error('PHONEMODE');
(()=>{const d=STAGES.vulcao;if(!d)return;
const DIR='modelos/vulcao/',ARQ=['pedra','ponta','ilha','cranio','demonio'],M={},OLHOS=[];let mundo=null;

/* junta todas as malhas de um nó numa geometria só (um grupo por material), no referencial do próprio nó */
function mesclar(no){no.updateMatrixWorld(true);const inv=new THREE.Matrix4().copy(no.matrixWorld).invert(),partes=[];
 no.traverse(o=>{if(!o.isMesh)return;const mt=new THREE.Matrix4().multiplyMatrices(inv,o.matrixWorld),g=o.geometry.clone();g.applyMatrix4(mt);
  (Array.isArray(o.material)?o.material:[o.material]).forEach((m,k,arr)=>{const gr=arr.length>1?g.groups[k]:null;partes.push({g,m,gr})})});
 const temCor=partes.some(p=>p.g.attributes.color),pos=[],nor=[],cor=[],idx=[],mats=[],grupos=[];let base=0;
 const ler=(a,i,c)=>{let v=a.array[i*a.itemSize+c];if(a.normalized){const t=a.array;v/=t instanceof Uint8Array?255:t instanceof Uint16Array?65535:1}return v};
 const feitas=new Map();
 partes.forEach(p=>{const g=p.g,P=g.attributes.position,Nn=g.attributes.normal,C=g.attributes.color;
  if(!feitas.has(g)){feitas.set(g,base);for(let i=0;i<P.count;i++){pos.push(P.getX(i),P.getY(i),P.getZ(i));nor.push(Nn?Nn.getX(i):0,Nn?Nn.getY(i):1,Nn?Nn.getZ(i):0);
    if(temCor)cor.push(C?ler(C,i,0):1,C?ler(C,i,1):1,C?ler(C,i,2):1)}base+=P.count}
  const b0=feitas.get(g),I=g.index,ini=idx.length,a=p.gr?p.gr.start:0,n=p.gr?p.gr.count:(I?I.count:P.count);
  for(let k=a;k<a+n;k++)idx.push(b0+(I?I.getX(k):k));let mi=mats.indexOf(p.m);if(mi<0){mi=mats.length;mats.push(p.m)}grupos.push([ini,idx.length-ini,mi])});
 const G=new THREE.BufferGeometry();G.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));G.setAttribute('normal',new THREE.Float32BufferAttribute(nor,3));
 if(temCor)G.setAttribute('color',new THREE.Float32BufferAttribute(cor,3));G.setIndex(idx);grupos.forEach(([s,c,m])=>G.addGroup(s,c,m));
 G.computeBoundingBox();G.computeBoundingSphere();return{g:G,m:mats.length>1?mats:mats[0]}}

/* materiais: sombra, névoa e olhos que pulsam */
function prepara(cena){cena.traverse(o=>{if(!o.isMesh)return;(Array.isArray(o.material)?o.material:[o.material]).forEach(m=>{
 if(/olho/.test(m.name)&&!OLHOS.includes(m)){m.userData.e0=m.emissiveIntensity||1;OLHOS.push(m)}})})}
const no=(cena,nome)=>{let r=null;cena.traverse(o=>{if(!r&&o.name===nome)r=o});return r};
const malha=(peca,sombra)=>{const m=new THREE.Mesh(peca.g,peca.m);m.castShadow=!!sombra;m.receiveShadow=true;m.userData.blender=1;return m};

function aplicar(){if(!mundo||mundo.userData.blender)return;if(ARQ.some(a=>!M[a]))return;mundo.userData.blender=1;
 const pedras=['pedra_a','pedra_b','pedra_c'].map(n=>mesclar(no(M.pedra,n))),ponta=mesclar(no(M.ponta,'ponta')),ilha=mesclar(no(M.ilha,'ilha')),cranio=mesclar(no(M.cranio,'cranio'));
 let np=0,ok={ilha:0,pedra:0,ponta:0,cranio:0,demonio:0};
 mundo.traverse(o=>{const t=o.userData&&o.userData.vul;if(!t)return;
  if(t==='ilha'&&o.isInstancedMesh){o.geometry=ilha.g;o.material=ilha.m;ok.ilha++}
  else if(t==='pedra'&&o.isMesh){const p=pedras[np++%3];o.geometry=p.g;o.material=p.m;o.castShadow=true;ok.pedra++}
  else if(t==='ponta'&&o.isMesh){o.geometry=ponta.g;o.material=ponta.m;ok.ponta++}
  else if(t==='cranio'){o.children.forEach(c=>{if(!c.isSprite)c.visible=false});o.add(malha(cranio,1));ok.cranio++}});
 /* demônio: esconde o corpo feito em código (fica só a aura dos olhos) e põe as 3 peças nos mesmos pivôs */
 const g=d.dx&&d.dx.demonio;if(g&&g.parent){const q=g.userData.parts;
  g.traverse(o=>{if(o.isMesh&&!o.userData.blender&&o.userData.dxb!=='halo')o.visible=false});
  [['corpo',g],['cabeca',q.head],['mandibula',q.jaw]].forEach(([n,pai])=>{const x=no(M.demonio,n);if(x&&pai)pai.add(malha(mesclar(x),1))});ok.demonio=1}
 console.log('[KART RUSH] vulcão com modelos do Blender:',JSON.stringify(ok))}

/* carrega os .glb (só pelo site) */
if(location.protocol!=='file:')glbLib(()=>{if(!THREE.GLTFLoader)return;const L=new THREE.GLTFLoader();
 ARQ.forEach(a=>L.load(DIR+a+'.glb',r=>{prepara(r.scene);M[a]=r.scene;aplicar()},undefined,()=>console.warn('[KART RUSH] sem modelo',DIR+a+'.glb')))});
on('construido',(dd,w)=>{if(dd!==d)return;mundo=w;aplicar()});
on('visuals',()=>{if(!OLHOS.length)return;const t=performance.now()/1000;OLHOS.forEach((m,i)=>m.emissiveIntensity=m.userData.e0*(.75+.35*Math.sin(t*2.2+i)))});
})();
