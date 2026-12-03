/* KART RUSH · teste da sala online com um "iPhone" (Safari) simulado.
   Uso: node tests/online-iphone.test.cjs
   Abre a TV e um celular no mesmo navegador e troca o PeerJS por um FakePeer (window.FakePeer) que conversa
   por BroadcastChannel. O FakePeer imita a regra do Safari: o canal de dados só fala TEXTO, então uma conexão
   pedida no modo binário (o padrão do PeerJS) nunca abre — era exatamente o "Conectando…" infinito do iPhone.
   O teste confere: o celular conecta, entra na sala, escolhe nome/cor, fica PRONTO e aparece na TV. */
const {chromium} = require('playwright');
const fs = require('fs'), path = require('path');
const RAIZ = path.join(__dirname, '..');

const FAKE = () => {
  const bc = new BroadcastChannel('fakepeer');
  const peers = {};
  class Conn {
    constructor(peer, other, cid, opts, remoto) {
      Object.assign(this, {peer, peer2: other, cid, opts: opts || {}, h: {}, open: false, remoto});
      this.serialization = this.opts.serialization || 'binary';
    }
    on(e, f) { (this.h[e] = this.h[e] || []).push(f); return this; }
    emit(e, ...a) { (this.h[e] || []).forEach(f => f(...a)); }
    send(d) {
      if (!this.open) return;
      const dado = this.serialization === 'json' ? JSON.stringify(d) : d;
      bc.postMessage({tipo: 'dado', para: this.peer2, cid: this.cid, dado, json: this.serialization === 'json'});
    }
    close() { this.open = false; bc.postMessage({tipo: 'fecha', para: this.peer2, cid: this.cid}); this.emit('close'); }
  }
  class FakePeer {
    constructor(id) {
      this.id = id || 'cel-' + Math.random().toString(36).slice(2, 8); this.h = {}; this.conns = {};
      peers[this.id] = this; setTimeout(() => this.emit('open', this.id), 30);
    }
    on(e, f) { (this.h[e] = this.h[e] || []).push(f); return this; }
    emit(e, ...a) { (this.h[e] || []).forEach(f => f(...a)); }
    connect(para, opts) {
      const cid = Math.random().toString(36).slice(2), c = new Conn(this, para, cid, opts);
      this.conns[cid] = c; window.__connOpts = opts || {};
      bc.postMessage({tipo: 'pede', de: this.id, para, cid, opts: opts || {}, safari: !!window.__SAFARI});
      return c;
    }
    destroy() { Object.values(this.conns).forEach(c => c.open && c.close()); delete peers[this.id]; }
    reconnect() {}
  }
  bc.onmessage = ({data: m}) => {
    const p = peers[m.para];
    if (!p) return;
    if (m.tipo === 'pede') {
      /* regra do Safari: sem JSON o canal de dados não abre (fica esperando para sempre) */
      if (m.safari && (m.opts.serialization || 'binary') !== 'json') return;
      const c = new Conn(p, m.de, m.cid, m.opts, true); p.conns[m.cid] = c; c.open = true;
      p.emit('connection', c); c.emit('open');
      bc.postMessage({tipo: 'aceita', para: m.de, cid: m.cid});
    } else if (m.tipo === 'aceita') {
      const c = p.conns[m.cid]; if (c) { c.open = true; c.emit('open'); }
    } else if (m.tipo === 'dado') {
      const c = p.conns[m.cid]; if (c) c.emit('data', m.json ? JSON.parse(m.dado) : m.dado);
    } else if (m.tipo === 'fecha') {
      const c = p.conns[m.cid]; if (c) { c.open = false; c.emit('close'); }
    }
  };
  window.FakePeer = FakePeer;
};

(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext();
  await ctx.addInitScript(FAKE);
  const tipos = {'.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.webp': 'image/webp', '.png': 'image/png', '.glb': 'model/gltf-binary'};
  await ctx.route('http://kart.teste/**', r => {
    const f = path.join(RAIZ, decodeURIComponent(new URL(r.request().url()).pathname));
    if (!f.startsWith(RAIZ) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) return r.fulfill({status: 404, body: ''});
    r.fulfill({status: 200, body: fs.readFileSync(f), contentType: tipos[path.extname(f)] || 'application/octet-stream'});
  });
  const erros = [];
  const tv = await ctx.newPage();
  tv.on('pageerror', e => erros.push('TV: ' + e.message));
  await tv.goto('http://kart.teste/index.html');
  await tv.waitForTimeout(2000);
  await tv.evaluate(() => openLobby());
  const sala = await tv.waitForFunction(() => online.peer && online.id, null, {timeout: 10000}).then(h => h.jsonValue());
  console.log('TV abriu a sala', sala);

  const cel = await ctx.newPage();
  await cel.setViewportSize({width: 390, height: 844});
  cel.on('pageerror', e => { if (!/PHONEMODE/.test(e.message)) erros.push('celular: ' + e.message); });
  await cel.addInitScript(() => { window.__SAFARI = true; });
  await cel.goto('http://kart.teste/index.html?join=' + sala);
  await cel.waitForFunction(() => /Conectado/.test(document.getElementById('pst').textContent), null, {timeout: 15000});
  console.log('celular:', await cel.textContent('#pst'), '· pediu', JSON.stringify(await cel.evaluate(() => window.__connOpts)));
  await cel.fill('#pn', 'IPHONE');
  await cel.click('#pc [data-c="2"]');
  await cel.click('#pr');
  await tv.waitForFunction(() => online.players.some(p => p.name === 'IPHONE' && p.ready), null, {timeout: 8000});
  const jog = await tv.evaluate(() => online.players.map(p => ({nome: p.name, cor: p.ci, pronto: p.ready})));
  console.log('na TV:', JSON.stringify(jog));
  await cel.screenshot({path: path.join(process.env.FOTOS || '.', 'celular_conectado.png')});
  if (erros.length) { console.log('ERROS:', erros); process.exitCode = 1; }
  else console.log('PASSOU — iPhone (Safari simulado) conectou, entrou na sala e ficou PRONTO na TV');
  await b.close();
})().catch(e => { console.error('FALHOU:', e.message); process.exit(1); });
