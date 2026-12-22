/* KART RUSH · QUARTO DOS GIGANTES 2.0
   Um quarto de verdade (6,40 x 5,00 m) modelado e iluminado no Blender. As medidas e o traçado vêm de
   blender/quarto/medidas.py (dx-quarto-dados.js); piso, paredes, móveis e brinquedos vêm de modelos/quarto/,
   com luz e sombra já gravadas na textura (blender/quarto/exportar.py). Enquanto não carregam, ou abrindo o
   arquivo direto do computador, aparecem caixas simples no mesmo lugar.
   Mecânicas do mapa: três tubos/aspirador, dominós, trem e salto do colchão. Relógios em tempo de simulação. */
if(window.PHONE)throw new Error('PHONEMODE');
(()=>{'use strict';
 const Q=KRRoomRules,D=KRQuarto,{P,Sf,Gl,Gw,Mt}=DX,PI=Math.PI,E=D.esc,[SX,SY,SZ]=D.sala;
 const COLORS=[0xD9483B,0x2F7FC1,0xF2B632];
 const gx=x=>(x-SX/2)*E,gz=y=>(SY/2-y)*E; // metros da planta -> jogo
 let room=null,round=0,clock=0,mem=new WeakMap();
 const active=()=>ST&&ST.id==='quarto'&&room;
 const memory=k=>{let m=mem.get(k);if(!m){m={prev:k.prog,cool:0,trip:null};mem.set(k,m)}return m};
 /* posição na volta (0-1) do ponto da planta mais perto da pista */
 const uDe=(x,y)=>{let b=0,bd=1e9;for(let i=0;i<N;i++){const q=(SP[i].x-gx(x))**2+(SP[i].z-gz(y))**2;if(q<bd){bd=q;b=i}}return b/N};
 const TREM=128; // meia distância entre as duas estações
 const d=DX.addMap({id:'quarto',nome:'QUARTO DOS GIGANTES',ico:'🧸',tema:'gelo',dif:3,
  sub:'Você virou um brinquedo! Pista de plástico pelo chão, pela cama e pela escrivaninha de um quarto de verdade.',
  menu:'3 tubos · aspirador · dominó · trem · colchão',pts:D.pts,
  fog:[0xD9D4CA,900,2600],hemi:[0xF3F1EC,0x8C7258,.78],sun:[0xFFE9CC,.62],sunDir:[.35,.85,-.5],dust:0xD8CFC0,
  sky:{top:0xBFD9EC,mid:0xE4EDF2,hor:0xF3EFE6,sunC:0xFFF3D6,sunD:[.4,.8,-.4],cloud:0},
  road:['#4B4F58','#F3F0EA','rgba(255,211,77,.95)'],bar:[0xE8590C,0xE8590C],cone:0xE26354,mm:'#F07C22',pit:'quarto',pitCor:'#B78F6D',saia:0xF07C22,
  fallMsg:'🧸 OPS! DE VOLTA AO QUARTO!',
  ter:{cell:26,margin:120,fall:18,bed:0,nat(){return 0},col(){return 0xCEAC86}},
  placas(){return[[.014,'QUARTO DOS GIGANTES','#FF9A40','Pequenos pilotos. Quarto gigante!'],[uDe(2.62,1.27),'DOMINÓ DESABANDO','#ED5868','A luz avisa o lado que vai cair'],[uDe(4.55,2.5),'ESCOLHA SEU TUBO','#7D65C9','Evite o X: o aspirador está ligado!'],[uDe(2.25,2.38),'EXPRESSO DE BRINQUEDO','#46B6CC','Luz vermelha: cuidado com o trem!'],[uDe(.95,2.75),'COLCHÃO ELÁSTICO','#8A70D1','A faixa roxa dá um salto'],[uDe(3.8,4.35),'ESCRIVANINHA','#46B6CC','Olha a altura!']]},
  cena(B,d){
   d.dx.T.mesh.visible=false;
   const casa=new THREE.Group();casa.name='quarto';B.add(casa);
   /* provisório: caixas nas medidas da planta */
   const K=DX.kit(),W2=SX*E,D2=SY*E,H2=SZ*E;K.def='matte';
   K.box(W2,4,D2,Sf(0xC49A6C),0,-2,0);K.box(W2,H2,4,Sf(0xDCE5E3),0,H2/2,-D2/2-2);K.box(W2,H2,4,Sf(0xEFE8DC),0,H2/2,D2/2+2);
   K.box(4,H2,D2,Sf(0xEFE8DC),-W2/2-2,H2/2,0);K.box(4,H2,D2,Sf(0xDCE5E3),W2/2+2,H2/2,0);
   const CX={cama:0x48678A,criado:0xF3F0EA,mesa:0xB98556,cadeira:0x5E7F86,guarda:0xF3F0EA,estante:0xB98556,tapete:0xE8DFCE,bau:0x3D7A78,urso:0xB07A48,aspirador:0xC93A3A,blocos:0x2F7FC1,bola:0xF2B632};
   for(const k in CX){const[x,y,w,p,h]=D.moveis[k],t=k==='mesa'?.04:h;K.box(w*E,t*E,p*E,Sf(CX[k]),gx(x+w/2),(h-t/2)*E,gz(y+p/2))}
   const prov=K.build({noShadow:true});casa.add(prov);carregar(casa,prov);

   const TX=3.55,TY=2.5;
   room={B,d,wrong:Q.wrongLane(round),tubeU:uDe(TX+.10,TY),tubeExit:uDe(TX-.32,TY),dom:[],trainU:uDe(2.10,1.945),bounceU:uDe(.95,3.35),lamps:[],labels:[],dust:[]};
   const tube=B.at(room.tubeU,0),tubeGroup=new THREE.Group();tubeGroup.position.set(tube.x,tube.y,tube.z);tubeGroup.rotation.y=tube.h;B.add(tubeGroup);tubeGroup.updateMatrixWorld(true);room.tube=tube;room.tubeGroup=tubeGroup;
   /* três túneis de argolas: dá para ver o kart lá dentro */
   const RA=W/6-.5;
   for(let lane=0;lane<3;lane++){
    const x=(lane-1)*W/3,C=COLORS[lane],kit=DX.kit();
    for(let z=0;z<=30;z+=5)kit.tor(RA,.75,P(C),x,0,z,null,PI,[1,1.25,1],18);
    for(const side of[-1,1])kit.box(.8,2,31,P(C),x+side*RA,1,15);
    tubeGroup.add(kit.build());
    const lamp=new THREE.Mesh(new THREE.SphereGeometry(1.2,10,8),new THREE.MeshBasicMaterial({color:0x73E3AB}));lamp.position.set(x,10.5,-1.5);tubeGroup.add(lamp);room.lamps.push(lamp);
    const cvs=cv(256,128,()=>{}),tex=new THREE.CanvasTexture(cvs);tex.encoding=THREE.sRGBEncoding;
    const sign=new THREE.Mesh(new THREE.PlaneGeometry(12.5,6.25),new THREE.MeshBasicMaterial({map:tex}));sign.position.set(x,15.5,-1);sign.rotation.y=PI;tubeGroup.add(sign);room.labels.push({cvs,tex});
   }
   /* copo transparente em cima do aspirador do quarto; a mangueira vai até o tubo com X */
   const[ax,ay,,ap]=D.moveis.aspirador,copo=tubeGroup.worldToLocal(new THREE.Vector3(gx(ax+.28),.215*E,gz(ay+ap/2)));
   const vac=DX.kit();vac.cyl(13,13,26,Gl(0xBFE3EC),copo.x,copo.y,copo.z,null,null,20);tubeGroup.add(vac.build());room.vacLocal={x:copo.x,y:copo.y,z:copo.z};
   const mangueira=()=>{const l=(room.wrong-1)*W/3,v=room.vacLocal,s=Math.sign(v.x);return new THREE.TubeGeometry(new THREE.CatmullRomCurve3([new THREE.Vector3(l,9,24),new THREE.Vector3(l,19,30),new THREE.Vector3(s*(W/2+12),26,28),new THREE.Vector3(v.x-s*14,24,v.z+26),new THREE.Vector3(v.x-s*2,21,v.z+44)]),40,2.6,10,false)};
   const hose=new THREE.Mesh(mangueira(),new THREE.MeshStandardMaterial({color:DX.lin(0x4A4E57),roughness:.5}));hose.castShadow=true;tubeGroup.add(hose);room.hose=hose;
   for(let i=0;i<9;i++){const puff=new THREE.Mesh(new THREE.IcosahedronGeometry(.6+i%3*.3),new THREE.MeshBasicMaterial({color:0xB9AC9B}));tubeGroup.add(puff);room.dust.push(puff)}
   room.paintSigns=()=>{for(let l=0;l<3;l++){const{cvs,tex}=room.labels[l],c=cvs.getContext('2d'),bad=l===room.wrong;c.fillStyle=bad?'#A02B41':'#126052';c.fillRect(0,0,256,128);c.strokeStyle='#FFFFFF';c.lineWidth=5;c.strokeRect(3,3,250,122);c.textAlign='center';c.font='bold 52px Arial';c.fillStyle='#FFFFFF';c.fillText(bad?'X':'OK',128,59);c.font='bold 22px Arial';c.fillText(bad?'ASPIRADOR':'PASSAGEM',128,96);tex.needsUpdate=true;room.lamps[l].material.color.set(bad?0xFF3E59:0x72E6B2)}
    room.hose.geometry.dispose();room.hose.geometry=mangueira()};room.paintSigns();
   /* seis dominós alternando os lados: metade da pista fica sempre livre */
   const HD=W/2-3;
   for(let i=0;i<6;i++){const u=uDe(3.15+i*.24,1.5),p=B.at(u,0),side=i%2?1:-1,base=new THREE.Group();base.position.set(p.x,p.y,p.z);base.rotation.y=p.h;B.add(base);
    const pivot=new THREE.Group();pivot.position.x=side*(W/2-2);base.add(pivot);
    const dk=DX.kit(),c1=i%2?0x2E3A59:0xF6F1E4,c2=i%2?0xF6F1E4:0x2E3A59;dk.rbox(8,HD,2.4,.8,P(c1),0,HD/2,0);
    for(const yy of[.25,.75])for(const xx of[-2,2])dk.ball(.75,c2,xx,yy*HD,-1.2,[1,1,.2]);dk.box(6.4,.4,.3,0xD3935A,0,HD/2,-1.2);pivot.add(dk.build());
    const mat=new THREE.MeshBasicMaterial({color:0xFFD75F,transparent:true,opacity:0,depthWrite:false}),warn=new THREE.Mesh(new THREE.PlaneGeometry(W/2-3,12),mat);warn.rotation.x=-PI/2;warn.position.set(side*W/4,.17,0);base.add(warn);room.dom.push({u,p,pivot,warn,index:i,side});
   }
   /* trem de madeira entre dois túneis de brinquedo; o vagão do meio é vazado */
   const trainP=B.at(room.trainU,0),rail=DX.kit(),y0=-trainP.y;
   rail.box(2*TREM+20,trainP.y-.2,13,Sf(0xC99F6B),0,y0/2-.2,0);
   for(const z of[-4.4,4.4])rail.box(2*TREM+20,.35,.8,Sf(0x8A5F38),0,.18,z);for(let x=-TREM;x<=TREM;x+=8)rail.box(2.6,.25,12.4,Sf(0xA87A48),x,.1,0);
   for(const s of[-1,1]){const t=rail.at(s*TREM,y0,0);for(const z of[-10.5,10.5])t.box(32,22,3,P(s<0?0xD9483B:0x3FA35B),0,11,z);t.box(34,3,26,P(0xF2B632),0,23.5,0);for(const x of[-11,0,11])for(const z of[-8,0,8])t.cyl(2.2,2.2,1.4,P(0xF2B632),x,25.6,z,null,null,14)}
   rail.box(1.2,12,1.2,0x36435C,-W/2-5,6+y0,-10);
   room.rail=B.put(rail,trainP.x,trainP.y+.2,trainP.z,trainP.h);const train=new THREE.Group();room.rail.add(train);room.train=train;room.trainP=trainP;
   for(let car=0;car<3;car++){const tk=DX.kit(),x=car*27-27,c=COLORS[car];
    if(car===1){tk.box(24,1.6,13,P(c),x,16,0);for(const s of[-1,1])tk.box(1.6,16,13,P(c),x+s*11,8.6,0)}
    else{tk.rbox(22,10,12,1.6,P(c),x,8,0);if(car===0){tk.box(9,6,11,P(0xF6D65D),x+4,15,0);tk.cyl(2.6,2.6,8,P(0x2B2F38),x-6,16,0)}}
    for(const xx of[-7,7])for(const s of[-1,1])tk.cyl(2.8,2.8,1.6,0x34384D,x+xx,3,s*6.4,[PI/2,0,0]);train.add(tk.build());
   }
   const signal=new THREE.Mesh(new THREE.SphereGeometry(2,12,8),new THREE.MeshBasicMaterial({color:0x63DDAB}));signal.position.set(-W/2-5,12.5,-10);room.rail.add(signal);room.signal=signal;
   /* faixa do salto no colchão e patinhos que saem voando */
   const bp=B.at(room.bounceU,0),pad=DX.kit();pad.rbox(28,.9,16,1.6,Sf(0xA985D8),0,.1,0);for(const x of[-8,0,8])pad.box(2,.2,11,Gw(0xFFF0CE),x,.62,0);room.pad=B.put(pad,bp.x,bp.y,bp.z,bp.h);
   const duck=DX.kit();duck.ball(1.6,P(0xFFD65C),0,1.6,0,[1,1,1.3]);duck.ball(1.1,P(0xFFD65C),0,3.2,.8);duck.box(1.2,.4,1.4,P(0xEF8E3F),0,3,2);duck.ball(.17,0x333545,-.5,3.6,1.7);duck.ball(.17,0x333545,.5,3.6,1.7);
   B.knock(duck,[[3.6,.6],[5.0,2.35],[2.1,1.5],[.95,1.6],[5.9,2.4]].map((q,i)=>{const p=B.at(uDe(q[0],q[1]),(i%2?1:-1)*(W/2-4));return{x:p.x,y:p.y,z:p.z,s:1,r:p.h}}),{rad:2.5,cor:0xFFD65C,som:390});
   d.dx.room=room; // para os testes
   B.anim(()=>{if(!active())return;for(const dom of room.dom){const a=Q.domino(clock,dom.index);dom.pivot.rotation.z=dom.side*a.angle;dom.warn.material.opacity=a.warning?.25+.35*Math.abs(Math.sin(clock*12)):a.danger?.18:0}
    const t=Q.train(clock);room.train.visible=t.active;room.train.position.x=t.x;room.train.children.forEach((c,i)=>c.visible=Math.abs(t.x+i*27-27)<TREM+3);room.signal.material.color.set(t.warning||t.active?0xFF4659:0x63DDAB);
    room.dust.forEach((p,i)=>{const a=clock*5+i;p.position.set(room.vacLocal.x+Math.cos(a)*6,room.vacLocal.y+Math.sin(a*1.3)*6,room.vacLocal.z+Math.sin(a)*6)});
   });
  }
 });
 Object.assign(d,{esc:1,W:D.W,semPilar:true,colado:true}); // pontos já em unidades do jogo; os apoios são os blocos do quarto

 /* quarto do Blender: textura com a luz gravada, sem custo de luz nem sombra */
 function carregar(casa,prov){if(location.protocol==='file:')return;const DIR='modelos/quarto/',TL=new THREE.TextureLoader(),AN=Math.min(8,R.capabilities.getMaxAnisotropy()),W2=SX*E,D2=SY*E,H2=SZ*E;
  const novo=new THREE.Group();let falta=8,erro=false;
  const fim=()=>{if(--falta||erro)return;casa.add(novo);casa.remove(prov);room&&(room.pronto=true);console.log('[KART RUSH] quarto do Blender carregado')};
  const falhou=a=>()=>{if(!erro)console.warn('[KART RUSH] sem',DIR+a);erro=true};
  const tex=(a,flip,cb)=>TL.load(DIR+a+'.jpg',t=>{t.encoding=THREE.sRGBEncoding;t.flipY=flip;t.anisotropy=AN;t.needsUpdate=true;cb(new THREE.MeshBasicMaterial({map:t}))},undefined,falhou(a+'.jpg'));
  [['piso',W2,D2,0,0,0,-PI/2,0],['teto',W2,D2,0,H2,0,PI/2,0],['norte',W2,H2,0,H2/2,-D2/2,0,0],['sul',W2,H2,0,H2/2,D2/2,0,PI],['oeste',D2,H2,-W2/2,H2/2,0,0,PI/2],['leste',D2,H2,W2/2,H2/2,0,0,-PI/2]].forEach(([a,w,h,x,y,z,rx,ry])=>
   tex(a,true,m=>{const q=new THREE.Mesh(new THREE.PlaneGeometry(w,h),m);q.position.set(x,y,z);q.rotation.set(rx,ry,0);q.scale.setScalar(1.006);novo.add(q);fim()}));
  glbLib(()=>{if(!THREE.GLTFLoader)return falhou('GLTFLoader')();['moveis','brinquedos'].forEach(a=>new THREE.GLTFLoader().load(DIR+a+'.glb',g=>tex(a,false,m=>{m.side=THREE.DoubleSide;g.scene.traverse(o=>{if(o.isMesh)o.material=m});novo.add(g.scene);fim()}),undefined,falhou(a+'.glb')))})}

 // Keep the map available in single races and championship with truthful count.
 if(!CAMP.includes('quarto'))CAMP.push('quarto');MODES.camp.sub=CAMP.length+' mapas · soma pontos';
 const oldStep=stepKart;
 function resetMotion(k){k.vy=0;k.gvy=0;k.air=false;k.pit=false;k.prevRamp=false;k.dOn=false;k.drift=0;k.boost=0;k.spin=0;k.bx=0;k.bz=0}
 function returnFromTube(k,m){const exit=ptAt(room.tubeExit,0),offset=Q.mod(exit.i-k.idx,N);k.prog+=offset;k.idx=k.fi=exit.i;k.x=exit.x;k.z=exit.z;k.y=k.gy=k.prevGy=exit.y;k.lat=0;k.h=k.mh=k.camH=exit.h;resetMotion(k);k.v=28;k.fallT=0;k.ghost=1.3;m.trip=null;m.cool=1.5;m.prev=k.prog;emit('respawn',k);say(k,'💨 CUSPIDO DE VOLTA! ACELERA!','#159B8B')}
 stepKart=function(k,inp,dt){
  if(!active())return oldStep(k,inp,dt);
  const m=memory(k);if(m.trip){const q=m.trip;q.t+=dt;k.fallT=2;k.v=0;const t=Math.min(1,q.t/.45),a=q.t*12,local=new THREE.Vector3(room.vacLocal.x+Math.cos(a)*4,room.vacLocal.y+Math.sin(a)*3,room.vacLocal.z+Math.sin(a)*4);room.tubeGroup.localToWorld(local);
   k.x=q.x+(local.x-q.x)*t;k.z=q.z+(local.z-q.z)*t;k.y=q.y+(local.y-q.y)*t;k.h+=dt*10;
   if(q.t>=1.8)returnFromTube(k,m);return;
  }
  m.cool=Math.max(0,m.cool-dt);const prev=k.prog;oldStep(k,inp,dt);
  if(state!=='go'||k.fin||k.fallT>0)return;
  if(m.cool<=0&&Q.crossed(prev,k.prog,Math.round(room.tubeU*N),N)&&Q.lane(k.lat,W)===room.wrong){resetMotion(k);k.fallT=2;m.trip={t:0,x:k.x,y:k.y,z:k.z};say(k,'🌀 ASPIRADOR! VOLTANDO EM 1,8s','#EA5268');if(k.human)sfx(130,.35,'sawtooth',.06);return}
  if(m.cool<=0&&!k.air){for(const dom of room.dom){const a=Q.domino(clock,dom.index);if(!a.danger)continue;const dx=k.x-dom.p.x,dz=k.z-dom.p.z,long=dx*Math.sin(dom.p.h)+dz*Math.cos(dom.p.h);const lateral=dx*Math.cos(dom.p.h)-dz*Math.sin(dom.p.h);if(Math.abs(lateral)<=W/2&&Q.dominoCollision(clock,dom.index,lateral,long,k.y-dom.p.y)){if(hitKart(k,{spin:.5,vmul:.45,msg:'🁢 DOMINÓ! OLHE A LUZ NO CHÃO.'}))m.cool=1.4;break}}
   const tr=Q.train(clock),p=room.trainP,dx=k.x-p.x,dz=k.z-p.z,lat=dx*Math.cos(p.h)-dz*Math.sin(p.h),long=dx*Math.sin(p.h)+dz*Math.cos(p.h),rel=lat-tr.x;
   if(Q.trainCollision(clock,lat,long,k.y-p.y)){if(hitKart(k,{spin:.6,vmul:.3,msg:'🚂 OLHE O SINAL DO TREM!'}))m.cool=1.4}
  }
  if(Q.crossed(prev,k.prog,Math.round(room.bounceU*N),N)&&Math.abs(k.lat)<11&&!k.air){k.air=true;k.vy=32;k.y+=.5;emit('jump',k);say(k,'🛏️ BOING! SALTO DO COLCHÃO!','#9362CD')}
  m.prev=k.prog;
 };
 // Bots aim for a safe tube and the open side of each domino. Same hazards as humans.
 const oldBot=botInput;
 botInput=function(k,dt){if(!active())return oldBot(k,dt);let desired=null;const ahead=u=>Q.mod(u*N-k.idx,N)*SEG;
  if(ahead(room.tubeU)<120){const chosen=room.wrong===1?0:1;desired=(chosen-1)*W/3}
  for(const dom of room.dom){if(ahead(dom.u)<75&&(Q.domino(clock,dom.index).warning||Q.domino(clock,dom.index).danger))desired=-dom.side*W*.27}
  if(desired!==null){k.botLat=desired;k.botT=1}const input=oldBot(k,dt);
  const tr=Q.train(clock);if(ahead(room.trainU)<55&&(tr.warning||tr.active)){input.thr=k.v>10?-1:0}
  return input;
 };
 on('start',()=>{mem=new WeakMap();clock=0;if(active()){room.wrong=Q.wrongLane(round++);room.lastBell=-1;room.paintSigns()}});
 on('update',dt=>{if(!active()||state!=='go')return;clock+=dt;const beat=Math.floor(clock*3);if(Q.train(clock).warning&&beat!==room.lastBell&&karts.some(k=>k.human&&Math.hypot(k.x-room.trainP.x,k.z-room.trainP.z)<160)){room.lastBell=beat;sfx(880,.12,'sine',.04)}});
})();
