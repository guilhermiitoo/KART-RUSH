/* ===== KART RUSH DELUXE · TELA DE ABERTURA =====
 A tela inicial usa a arte de abertura (deluxe/abertura.webp) no lugar da vitrine 3D girando: o logo é o da própria arte e
 as 5 opções (1 a 4 jogadores e online) ficam numa faixa embaixo, sem cobrir os personagens. Enquanto ela está aberta,
 a cena 3D do menu não é desenhada (economiza a placa de vídeo). As outras telas (mapa, garagem, sala, resultado) continuam iguais. */
if(window.PHONE)throw new Error('PHONEMODE');
(()=>{
const css=document.createElement('style');css.textContent=`
#rmHome{background:#1B1550 url(deluxe/abertura.webp) center 35%/cover no-repeat}
#rmHome::before{content:'';position:absolute;inset:0;pointer-events:none;background:linear-gradient(180deg,rgba(16,10,50,0) 52%,rgba(16,10,50,.55) 72%,rgba(12,8,40,.92) 100%)}
#rmHome .rm-hw{left:3vw;right:3vw;top:auto;bottom:9vh;width:auto;display:block}
#rmHome .rm-hw .logo{display:none}
#rmHome .rm-modes{flex-direction:row;gap:1.2vw;align-items:flex-end}
#rmHome .rm-mb{flex:1 1 0;width:auto!important;min-width:0;height:13.5vh;flex-direction:column;align-items:center;justify-content:center;gap:.7vh;padding:1vh .8vw;
 background:linear-gradient(180deg,rgba(42,26,85,.92),rgba(20,14,60,.92));border:.3vh solid rgba(255,255,255,.28);border-radius:1.6vh;box-shadow:0 .7vh 0 rgba(10,6,30,.75),0 1.4vh 3vh rgba(0,0,0,.35)}
#rmHome .rm-mb .n{display:none}#rmHome .rm-mb .pc{display:none}
#rmHome .rm-mb .t{flex:none;text-align:center;width:100%}
#rmHome .rm-mb .t b{font-family:Bungee,'Arial Black',sans-serif;font-weight:400;font-size:2.7vh;letter-spacing:.02em;-webkit-text-stroke:.12vh #2A1A55;text-shadow:0 .35vh 0 #2A1A55}
#rmHome .rm-mb .t small{justify-content:center;font-size:1.2vh;white-space:normal;line-height:1.25;margin-top:.35vh}
#rmHome .rm-mb .who{gap:.3vw}#rmHome .rm-mb .who i{width:2.6vh;height:2.6vh;font-size:.95vh}#rmHome .rm-mb .who .o6{width:auto;font-size:1.1vh;white-space:nowrap;padding:0 .9vw}
#rmHome .rm-mb .ar{display:none}
#rmHome .rm-mb.on{transform:skewX(-11deg) translateY(-1.4vh);background:linear-gradient(180deg,#FFB052 0%,#FF6B22 60%,#E4501B 100%);border-color:#FFD43B;box-shadow:0 .8vh 0 #95330B,0 0 4.5vh rgba(255,140,40,.75)}
#rmHome .rm-mb.ol.on{background:linear-gradient(180deg,#7CC8FF 0%,#2E9BFF 60%,#1C64D8 100%);box-shadow:0 .8vh 0 #0D3A86,0 0 4.5vh rgba(46,155,255,.7)}
#rmHome .rm-mb.go{animation:dxGo .3s ease}@keyframes dxGo{50%{transform:skewX(-11deg) translateY(-2.2vh) scale(1.05);filter:brightness(1.3)}}
@keyframes rmIn{from{opacity:0;transform:skewX(-11deg) translateY(6vh)}}
#rmHome .rm-hf{bottom:2.2vh}
/* cada modo tem a sua cor e um desenho grande */
#rmHome .rm-hw{bottom:9.5vh}#rmHome .rm-mb{--m:#2E9BFF;height:17.5vh;gap:.8vh;border-top:.8vh solid var(--m);border-radius:2vh}
#rmHome .rm-mb:nth-child(2){--m:#FF8A2A}#rmHome .rm-mb:nth-child(3){--m:#2FC98A}#rmHome .rm-mb:nth-child(4){--m:#FF5468}#rmHome .rm-mb:nth-child(5){--m:#B46BFF}
#rmHome .rm-mb .t b{font-size:3.1vh;white-space:nowrap}#rmHome .rm-mb .t small{font-size:1.75vh;letter-spacing:.03em;text-transform:none;color:#E6EBFF;margin-top:.7vh}
#rmHome .rm-mb .who i{width:3.4vh;height:3.4vh;font-size:1.3vh}#rmHome .rm-mb .who .o6{font-size:1.5vh;height:3.4vh}
#rmHome .rm-mb.on,#rmHome .rm-mb.ol.on{background:linear-gradient(180deg,color-mix(in srgb,var(--m) 82%,#fff),var(--m) 60%,color-mix(in srgb,var(--m) 78%,#1B1550));border-color:#FFF3C4;box-shadow:0 .8vh 0 color-mix(in srgb,var(--m) 55%,#1B1550),0 0 4.5vh var(--m)}
#rmHome .rm-mb.on .t small{color:#fff;text-shadow:0 .15vh .5vh rgba(20,10,50,.7)}
/* atalhos no canto */
#dxTop{position:absolute;right:2.4vw;top:2.6vh;display:flex;gap:1.2vh;z-index:3}
#dxTop button{width:6.4vh;height:6.4vh;min-width:44px;min-height:44px;border-radius:50%;border:.3vh solid rgba(255,255,255,.75);background:rgba(27,21,80,.88);color:#fff;cursor:pointer;display:flex;align-items:center;justify-content:center;box-shadow:0 .5vh 0 rgba(10,6,30,.6);transition:transform .15s,background .15s}
#dxTop button:hover,#dxTop button:focus-visible,#dxNovo:focus-visible{background:#FF6B22;transform:translateY(-.3vh);outline:none;border-color:#FFD43B}#dxTop svg{width:55%;height:55%}#dxTop .off{opacity:.65}
/* destaque do mapa novo */
#dxNovo{position:absolute;left:2.4vw;top:2.6vh;z-index:3;width:27vh;padding:0;border:.4vh solid #FFD43B;border-radius:2vh;overflow:hidden;background:#1B1550;color:#fff;cursor:pointer;text-align:left;box-shadow:0 .7vh 0 rgba(10,6,30,.6),0 1.4vh 3vh rgba(0,0,0,.35);transition:transform .15s}
#dxNovo:hover{transform:translateY(-.4vh) scale(1.02)}#dxNovo img{display:block;width:100%;aspect-ratio:16/9;object-fit:cover}
#dxNovo em{position:absolute;left:1vh;top:1vh;font:800 1.5vh Oxanium,sans-serif;letter-spacing:.06em;background:#E8202A;padding:.4vh 1vh;border-radius:99px}
#dxNovo b{display:block;padding:1vh 1.2vh 1.2vh;font:400 1.75vh/1.2 Bungee,'Arial Black',sans-serif}
/* celular em pé: um modo por linha, sem cortar o logo */
@media (max-aspect-ratio:1/1){
 #rmHome{background-size:auto 56vw,cover;background-image:url(deluxe/abertura.webp),linear-gradient(180deg,#3FA0F0,#1B1550 60%);background-position:center 74px,center}
 #rmHome::before{display:none}
 #rmHome .rm-hw{bottom:auto;top:calc(56vw + 92px);left:6vw;right:6vw;height:calc(100% - 56vw - 108px)}
 #rmHome .rm-modes{flex-direction:column;align-items:stretch;gap:min(1.6vh,14px);height:100%}
 #rmHome .rm-mb,#rmHome .rm-mb.on{flex:1 1 0;max-height:104px;height:auto;flex-direction:row;justify-content:space-between;padding:6px 18px;border-top-width:.3vh;border-left:8px solid var(--m);transform:none;animation:none;border-radius:16px}
 #rmHome .rm-mb.on{border-left-color:#FFF3C4}#rmHome .rm-mb .t{text-align:left;width:auto}#rmHome .rm-mb .t b{font-size:19px}#rmHome .rm-mb .t small{font-size:14px;justify-content:flex-start}
 #rmHome .rm-mb>*{transform:none!important}#rmHome .rm-mb .who{gap:4px}#rmHome .rm-mb .who i{width:26px;height:26px;font-size:10px}#rmHome .rm-mb .who .o6{font-size:12px;height:26px;padding:0 10px}
 #rmHome .rm-hf{display:none}
 #dxNovo{top:12px;left:12px;width:auto;max-width:calc(100% - 178px);display:flex;align-items:center;height:50px;border-width:2px;border-radius:14px}#dxNovo img{width:58px;height:100%;flex:none}#dxNovo em{display:none}#dxNovo b{font-size:11px;padding:0 10px}#dxNovo b::before{content:'NOVO MAPA';display:block;color:#FFD43B;font-size:9px}
 #dxTop{top:14px;right:12px;gap:8px}#dxTop button{width:44px;height:44px}}
/* no toque não existe tecla para mostrar */
@media (hover:none) and (pointer:coarse){#rmHome .rm-hf{display:none}#rmHome .rm-hw{bottom:4vh}
 @media (min-aspect-ratio:1/1){#rmHome .rm-mb{height:23vh}#rmHome .rm-mb .t b{font-size:3.9vh}#rmHome .rm-mb .t small{font-size:2.9vh}#rmHome .rm-mb .who i{width:4.4vh;height:4.4vh;font-size:1.8vh}#rmHome .rm-mb .who .o6{font-size:2.3vh;height:4.4vh}#dxNovo b{font-size:2.3vh}#dxNovo em{font-size:2.1vh}}
 @media (max-aspect-ratio:1/1){#rmHome .rm-hw{bottom:auto}}}
body.dxHome #vcard,body.dxHome .sig{display:none!important}
`;document.head.appendChild(css);
/* imagem pronta antes de abrir */
const pre=new Image();pre.src='deluxe/abertura.webp';
/* atalhos (como jogar, música, tela cheia) e destaque do mapa novo */
{const home=document.getElementById('rmHome'),top=document.createElement('div'),nv=document.createElement('button');top.id='dxTop';nv.id='dxNovo';nv.type='button';
 const sv=d=>'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">'+d+'</svg>';
 const bt=(rot,ico,fn)=>{const b=document.createElement('button');b.type='button';b.title=rot;b.setAttribute('aria-label',rot);b.innerHTML=sv(ico);b.addEventListener('click',()=>{fn();b.blur()});top.appendChild(b);return b};
 bt('Como jogar','<path d="M8.5 9a3.6 3.6 0 1 1 5.3 3.2c-1.2.7-1.8 1.3-1.8 2.6"/><path d="M12 19h.01"/>',()=>window.TUT&&TUT.abrir());
 const NOTA='<path d="M9 18V6l11-2v12"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="17.5" cy="16" r="2.5"/>',som=bt('Música',NOTA,()=>RMENU.setSom(!RMENU.snd));
 let vs=null;const upd=()=>{if(vs===RMENU.snd)return;vs=RMENU.snd;som.classList.toggle('off',!vs);som.setAttribute('aria-pressed',vs);som.innerHTML=sv(NOTA+(vs?'':'<path d="M3 3l18 18"/>'))};upd();setInterval(upd,300);
 const H=document.documentElement;if(H.requestFullscreen)bt('Tela cheia','<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/>',()=>document.fullscreenElement?document.exitFullscreen():H.requestFullscreen().catch(()=>{}));
 nv.innerHTML='<img src="deluxe/novo-quarto.webp" alt=""><em>NOVO MAPA</em><b>QUARTO DOS GIGANTES</b>';nv.addEventListener('click',()=>{nv.blur();SEL='quarto';RMENU.show('map')});
 home.append(nv,top)}
/* na tela inicial não desenha a vitrine 3D */
const _sd=srDraw;srDraw=function(w,h){const home=state==='menu'&&window.RMENU&&RMENU.scr==='home';document.body.classList.toggle('dxHome',!!home);if(home)return true;return _sd(w,h)};
})();
