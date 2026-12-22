/* ===== KART RUSH DELUXE · GADGETS =====
 Graça de efeito fraco, 1 uso por volta: buzina para todo jogador (Q, Ctrl direito ou Y no controle);
 os robôs também usam luva de boxe e gota de óleo. */
if(window.PHONE)throw new Error('PHONEMODE');
(()=>{const {P,Mt}=DX,PI=Math.PI,ICO={g_buzina:'📯',g_luva:'🥊',g_oleo:'🛢️'};
/* ---------- GADGETS ---------- */
const GX={fx:[]};const snd=(f,d,tp,v)=>{try{sfx(f,d,tp,v)}catch(e){}};
const frente=(k,max,cone)=>{let best=null,bd=1e9;for(const o of karts){if(o===k||o.fallT>0)continue;const dx=o.x-k.x,dz=o.z-k.z,d=Math.hypot(dx,dz);if(d>max)continue;const a=Math.abs(wrap(Math.atan2(dx,dz)-k.h));if(a<cone&&d<bd){bd=d;best=o}}return best};
const GAD={
 g_buzina:{use(k){snd(220,.35,'sawtooth',.09);snd(165,.4,'square',.06);let n=0;for(const o of karts){if(o===k)continue;const dx=o.x-k.x,dz=o.z-k.z,d=Math.hypot(dx,dz);if(d<30&&Math.abs(wrap(Math.atan2(dx,dz)-k.h))<.9){o.gSusto=.7;if(o.dx)o.dx.hit=Math.max(o.dx.hit,.5);say(o,'📯 FOOOM! QUE SUSTO!','#FFD43B');n++}}
  for(let i=0;i<14;i++){const a=k.h+(Math.random()-.5)*.8;DX.smoke({x:k.x+Math.sin(k.h)*3,y:k.y+2,z:k.z+Math.cos(k.h)*3,vx:Math.sin(a)*14,vy:1,vz:Math.cos(a)*14,life:.5,s0:.6,s1:2.6,col:0xFFF2C0,a:.45,d:3})}return n?'📯 '+n+' ASSUSTADO'+(n>1?'S':'')+'!':'📯 FOOOM!'}},
 g_luva:{use(k){let alvo=null,bd=9;for(const o of karts){if(o===k||o.fallT>0)continue;const d=Math.hypot(o.x-k.x,o.z-k.z);if(d<bd&&Math.abs(o.y-k.y)<3){bd=d;alvo=o}}
  const rx=Math.cos(k.h),rz=-Math.sin(k.h),s=alvo?Math.sign((alvo.x-k.x)*rx+(alvo.z-k.z)*rz)||1:1;
  const K=DX.kit();K.ball(.9,P(0xE8202A),0,0,0,[1,1,1.2]);K.ball(.45,P(0xE8202A),.3,.2,.5);K.cyl(.5,.5,.6,P(0xFFFFFF),0,0,-1,[PI/2,0,0]);K.limb([0,0,-1.2],[0,0,-3.4],.12,Mt(0xD5DAE2));const g=K.build();g.rotation.y=-s*PI/2;g.position.set(s*1.6,1.5,0);k.g.add(g);GX.fx.push({t:.45,tp:'luva',g,k,s});snd(140,.15,'square',.08);
  if(alvo){alvo.bx=(alvo.bx||0)+rx*s*24;alvo.bz=(alvo.bz||0)+rz*s*24;alvo.v*=.92;if(alvo.dx){alvo.dx.hit=1;alvo.dx.rollV+=s*10}rumble(alvo,.6);say(alvo,'🥊 LEVOU UMA LUVADA!','#FF6B6B');
   DX.burst('spark',(k.x+alvo.x)/2,k.y+1.5,(k.z+alvo.z)/2,16,{sp:8,up:5,col:[0xFFFFFF,0xFFD43B],s0:.5,s1:.05,life:.4});return '🥊 POW! EM '+alvo.name+'!'}return '🥊 SOCO NO AR!'}},
 g_oleo:{use(k){if(ITEMS.oleo){ITEMS.oleo.use(k);return null}return '🛢️'}}};
DX.GAD=GAD;
function usaGadget(k){if(!k.gadId||!GAD[k.gadId]||k.gadN<=0||k.fallT>0||state!=='go')return;k.gadN--;const msg=GAD[k.gadId].use(k);if(msg&&k.human)say(k,msg,'#FFD43B');}
on('update',dt=>{for(let i=GX.fx.length-1;i>=0;i--){const f=GX.fx[i];f.t-=dt;let fim=false;
 if(f.tp==='luva'){const u=Math.max(0,f.t)/.45;f.g.position.x=f.s*(1.6+Math.sin((1-u)*PI)*3.2);if(f.t<=0){f.k.g.remove(f.g);fim=true}}
 if(fim)GX.fx.splice(i,1)}
 for(const k of karts){if(k.gSusto>0)k.gSusto=Math.max(0,k.gSusto-dt);}});
/* susto: o volante treme um pouco */
on('kart',(k,inp,dt)=>{if(k.gSusto>0)k.h+=Math.sin(DX.t*38)*.9*dt;
 /* recarrega o gadget a cada volta nova */
 const lap=Math.floor(k.prog/N);if(lap>(k.gadLap==null?0:k.gadLap)){k.gadLap=lap;k.gadN=1}
 /* robôs também usam (com calma) */
 if(!k.human&&k.gadId&&k.gadN>0&&state==='go'&&Math.random()<dt*.25){const o=frente(k,k.gadId==='g_luva'?8:28,k.gadId==='g_luva'?PI:.6);if(o||k.gadId==='g_oleo')usaGadget(k)}});

/* ---------- entrada: Q (P1), Ctrl direito ou ponto (P2), botão Y do controle ---------- */
{const _hi=humanInput;humanInput=function(k){const r=_hi(k);if(k.ctrl==='phone'||!k.gadId)return r;const hi=humans.indexOf(k),one=humans.length===1;let g=false;
 if(one||hi===0)g=g||!!keys.KeyQ;if(one||hi===1)g=g||!!keys.ControlRight||!!keys.Period;
 const ps=pads(),p=humans.length>=3?(typeof padFor==='function'?padFor(hi):null):(one?ps[0]:(hi===1?ps[0]:ps[1]));
 if(p&&p.buttons[3]&&p.buttons[3].pressed){g=true;if(!(p.buttons[2]&&p.buttons[2].pressed)&&!(keys.Space&&(one||hi===0))&&!((keys.Enter||keys.NumpadEnter)&&(one||hi===1)))r.item=false}
 if(g&&!k.gadHeld)usaGadget(k);k.gadHeld=g;return r}}

/* ---------- na largada: jogador com a buzina, robôs variam ---------- */
{const _nk=newKart;newKart=function(slot,o){const k=_nk(slot,o);k.gadId=o.human?(o.ctrl==='local'?'g_buzina':null):['g_buzina','g_luva','g_oleo'][Math.floor(Math.random()*3)];k.gadN=1;k.gadLap=0;return k}}
on('start',()=>{GX.fx.forEach(f=>{if(f.g&&f.g.parent)f.g.parent.remove(f.g);});GX.fx.length=0});

/* ---------- HUD: casa do gadget ---------- */
{const s=document.createElement('style');s.textContent=`.dxg{position:relative;flex:none;width:7.6vh;height:7.6vh;border-radius:50%;margin-bottom:1vh;background:rgba(16,24,46,.86);border:.35vh solid #FFD43B;display:flex;align-items:center;justify-content:center;font-size:3.8vh;box-shadow:0 0 2vh rgba(255,212,59,.5);transition:filter .2s,opacity .2s}
.dxg.off{filter:grayscale(1);opacity:.45;box-shadow:none;border-color:rgba(255,255,255,.3)}.dxg i{position:absolute;bottom:-1.2vh;left:50%;transform:translateX(-50%);font-style:normal;font-family:Oxanium,sans-serif;font-weight:800;font-size:1.1vh;color:#2A1A55;background:#FFD43B;border-radius:.5vh;padding:0 .5vw;white-space:nowrap}
.dxg.off i{display:none}body.dxN .dxg{width:5.2vh;height:5.2vh;font-size:2.6vh;margin:0}body.dxN .dxg.off{display:none}body.dxN .dxg i{font-size:.9vh;bottom:-.9vh}`;document.head.appendChild(s)}
const tg=k=>{if(k.ctrl==='phone')return'';const hi=humans.indexOf(k),np=pads().length;if(np&&(humans.length===1||hi<np))return'Y';return humans.length===1||hi===0?'Q':hi===1?'CTRL':''};
on('hudbuild',(k,el)=>{if(!k.gadId)return;const d=document.createElement('div');d.className='dxg';d.innerHTML=ICO[k.gadId]+'<i>'+tg(k)+'</i>';el.querySelector('.bl').appendChild(d);k.gadEl=d});
on('hud',()=>{for(const k of humans)if(k.gadEl)k.gadEl.classList.toggle('off',!(k.gadN>0))});
})();
