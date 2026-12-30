// Agente 02 - POST DE LUXO (pedido do Jackson em 06/12/2026)
// 11/12/2026: casas de até R$ 600 mil, 8 fotos (a fachada SEMPRE primeiro) + slide do preço = 9 imagens 1080x1350.
// 1: capa (fachada) com "CASA COM <DESTAQUE> POR MENOS DO QUE VOCÊ IMAGINA" (13/12; antes "VOCÊ MORARIA AQUI?") | 2 a 8: fotos, as primeiras com um destaque | 9: o preço revelado + chamada.
// O preço fica só no fim de propósito: a pessoa arrasta até o último slide (mais tempo no post = mais alcance).
const path = require('path');
const { createCanvas, loadImage, GlobalFonts } = require('@napi-rs/canvas');

const F = path.join(__dirname, 'fonts');
GlobalFonts.registerFromPath(path.join(F, 'Lora-Medium.ttf'), 'LoraAG');
GlobalFonts.registerFromPath(path.join(F, 'Inter-Medium.otf'), 'InterAG');
GlobalFonts.registerFromPath(path.join(F, 'Inter-ExtraBold.otf'), 'InterAGX');

const W = 1080, H = 1350;
const OURO = '#10b981'; // 13/12: Jackson trocou o amarelo por verde esmeralda (antes #f5c84c)

function cover(x, img, X, Y, w, h) {
  const s = Math.max(w / img.width, h / img.height);
  const iw = img.width * s, ih = img.height * s;
  x.save(); x.beginPath(); x.rect(X, Y, w, h); x.clip();
  x.drawImage(img, X + (w - iw) / 2, Y + (h - ih) / 2, iw, ih);
  x.restore();
}
function sombraBaixo(x, de, ate, forca) {
  const g = x.createLinearGradient(0, de, 0, ate);
  g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(0,0,0,${forca})`);
  x.fillStyle = g; x.fillRect(0, de, W, ate - de);
}
function sombraTopo(x) {
  const g = x.createLinearGradient(0, 0, 0, 220);
  g.addColorStop(0, 'rgba(0,0,0,0.45)'); g.addColorStop(1, 'rgba(0,0,0,0)');
  x.fillStyle = g; x.fillRect(0, 0, W, 220);
}
// barrinhas de progresso no topo (cara de story: mostra que tem mais para arrastar)
function progresso(x, n, total) {
  const m = 40, gap = 10, w = (W - 2 * m - gap * (total - 1)) / total;
  for (let i = 0; i < total; i++) {
    x.fillStyle = i <= n ? 'rgba(255,255,255,0.95)' : 'rgba(255,255,255,0.35)';
    x.beginPath(); x.roundRect(m + i * (w + gap), 36, w, 7, 4); x.fill();
  }
}
function espacado(x, t, px, cor, sp, X, Y, alinhar = 'left', fonte = 'InterAG') {
  x.font = `${px}px ${fonte}`; x.fillStyle = cor; x.textAlign = 'left'; x.textBaseline = 'alphabetic';
  const letras = [...t];
  const larg = letras.reduce((a, c) => a + x.measureText(c).width + sp, 0) - sp;
  let cx = alinhar === 'right' ? X - larg : alinhar === 'center' ? X - larg / 2 : X;
  for (const c of letras) { x.fillText(c, cx, Y); cx += x.measureText(c).width + sp; }
  return larg;
}
function pilula(x, t, X, Y, { fundo = 'rgba(0,0,0,0.55)', cor = '#fff', px = 26, alinhar = 'left' } = {}) {
  x.font = `${px}px InterAGX`;
  const larg = [...t].reduce((a, c) => a + x.measureText(c).width + 3, 0) - 3;
  const w = larg + 48, h = px + 30;
  const bx = alinhar === 'center' ? X - w / 2 : X;
  x.fillStyle = fundo; x.beginPath(); x.roundRect(bx, Y, w, h, h / 2); x.fill();
  espacado(x, t, px, cor, 3, bx + 24, Y + h / 2 + px * 0.36, 'left', 'InterAGX');
  return { w, h };
}
function caber(x, t, fonte, max, px, min) {
  while (px > min) { x.font = `${px}px ${fonte}`; if (x.measureText(t).width <= max) break; px -= 2; }
  return px;
}
function rodape(x, corretor, creci) {
  espacado(x, `${corretor.toUpperCase()} · CORRETOR · CRECI ${creci}`, 18, 'rgba(255,255,255,0.85)', 4, W / 2, H - 38, 'center');
}

// 1) CAPA
async function capaLuxo(d) {
  const c = createCanvas(W, H); const x = c.getContext('2d');
  cover(x, await loadImage(d.foto), 0, 0, W, H);
  sombraTopo(x); sombraBaixo(x, H * 0.42, H, 0.86);
  progresso(x, 0, d.total || 5);
  pilula(x, d.etiqueta.toUpperCase(), 40, 74, { fundo: 'rgba(255,255,255,0.92)', cor: '#111', px: 22 });
  // gancho
  x.textAlign = 'left'; x.textBaseline = 'alphabetic';
  x.font = '112px InterAGX'; x.fillStyle = '#fff';
  x.save(); x.shadowColor = 'rgba(0,0,0,0.5)'; x.shadowBlur = 18;
  // 13/12: gancho novo (opcao 2 do Jackson): CASA COM <DESTAQUE> / POR MENOS / DO QUE VOCE IMAGINA
  const l1 = `CASA COM ${(d.destaque || 'condomínio fechado').toUpperCase()}`;
  caber(x, l1, 'InterAGX', W - 112, 84, 48); x.fillText(l1, 56, H - 420);
  x.restore();
  x.font = '128px InterAGX';
  const wq = x.measureText('POR MENOS').width;
  x.fillStyle = OURO; x.fillRect(48, H - 400, wq + 26, 134);
  x.fillStyle = '#fff'; x.fillText('POR MENOS', 60, H - 290);
  x.save(); x.shadowColor = 'rgba(0,0,0,0.5)'; x.shadowBlur = 18;
  caber(x, 'DO QUE VOCÊ IMAGINA', 'InterAGX', W - 112, 76, 48); x.fillStyle = '#fff'; x.fillText('DO QUE VOCÊ IMAGINA', 56, H - 180);
  x.restore();
  // linha de apoio
  espacado(x, d.linha.toUpperCase(), 24, '#fff', 4, 58, H - 120);
  espacado(x, 'ARRASTE E VEJA O PREÇO NO FINAL  →', 22, OURO, 5, 58, H - 76, 'left', 'InterAGX');
  return c.encode('jpeg', 92);
}

// 2 a 4) FOTO COM UM DESTAQUE
async function fotoLuxo(d) {
  const c = createCanvas(W, H); const x = c.getContext('2d');
  cover(x, await loadImage(d.foto), 0, 0, W, H);
  // foto tratada (d.limpa): sem sombra nem barra por cima, para nao apagar a cor
  if (d.limpa) return c.encode('jpeg', 95);
  sombraTopo(x); sombraBaixo(x, H * 0.66, H, 0.7);
  progresso(x, d.n, d.total || 5);
  if (d.destaque) {
    const px = caber(x, d.destaque.toUpperCase(), 'InterAGX', 940, 64, 40);
    x.font = `${px}px InterAGX`; x.fillStyle = '#fff'; x.textAlign = 'left';
    x.save(); x.shadowColor = 'rgba(0,0,0,0.6)'; x.shadowBlur = 16;
    x.fillText(d.destaque.toUpperCase(), 56, H - 150); x.restore();
    x.fillStyle = OURO; x.fillRect(58, H - 128, 120, 8);
  }
  if (d.sub) espacado(x, d.sub.toUpperCase(), 22, 'rgba(255,255,255,0.92)', 4, 58, H - 82);
  return c.encode('jpeg', 92);
}

// 5) PREÇO REVELADO + CHAMADA
async function fechoLuxo(d) {
  const c = createCanvas(W, H); const x = c.getContext('2d');
  const img = await loadImage(d.foto);
  x.save(); x.filter = 'blur(26px)'; cover(x, img, -50, -50, W + 100, H + 100); x.restore();
  x.fillStyle = 'rgba(8,10,16,0.66)'; x.fillRect(0, 0, W, H);
  progresso(x, (d.total || 5) - 1, d.total || 5);
  x.textAlign = 'center';
  espacado(x, 'E AÍ, QUANTO VOCÊ ACHOU QUE CUSTAVA?', 30, 'rgba(255,255,255,0.9)', 3, W / 2, 300, 'center', 'InterAGX');
  // preço
  const px = caber(x, d.preco, 'InterAGX', 960, 150, 80);
  x.font = `${px}px InterAGX`; x.fillStyle = OURO; x.textAlign = 'center';
  x.save(); x.shadowColor = 'rgba(245,200,76,0.45)'; x.shadowBlur = 30; x.fillText(d.preco, W / 2, 470); x.restore();
  // ficha em uma linha + local
  espacado(x, d.ficha.toUpperCase(), 26, '#fff', 4, W / 2, 560, 'center');
  x.font = caber(x, d.local, 'LoraAG', 940, 50, 30) + 'px LoraAG'; x.fillStyle = '#fff'; x.textAlign = 'center';
  x.fillText(d.local, W / 2, 650);
  // divisor
  x.fillStyle = 'rgba(255,255,255,0.3)'; x.fillRect(W / 2 - 220, 720, 440, 2);
  // chamadas
  espacado(x, 'SALVE PARA MOSTRAR PARA QUEM', 30, '#fff', 3, W / 2, 820, 'center', 'InterAGX');
  espacado(x, 'VAI MORAR COM VOCÊ', 30, '#fff', 3, W / 2, 866, 'center', 'InterAGX');
  pilula(x, 'QUER VISITAR? ME CHAME NO DIRECT', W / 2, 950, { fundo: OURO, cor: '#fff', px: 30, alinhar: 'center' });
  espacado(x, `CÓDIGO ${d.codigo}`, 20, 'rgba(255,255,255,0.7)', 5, W / 2, 1110, 'center');
  rodape(x, d.corretor, d.creci);
  return c.encode('jpeg', 92);
}

// 17/12: Jackson achou "Casa com suite" fraco. Modelos novos de capa (d.modelo = 'preco' | 'chute' | 'bolso')
const milhar = v => `R$ ${Math.round(v / 1000)} MIL`;
async function capaLuxoV2(d) {
  const c = createCanvas(W, H); const x = c.getContext('2d');
  cover(x, await loadImage(d.foto), 0, 0, W, H);
  sombraTopo(x); sombraBaixo(x, H * 0.38, H, 0.9);
  progresso(x, 0, d.total || 6);
  pilula(x, d.etiqueta.toUpperCase(), 40, 74, { fundo: 'rgba(255,255,255,0.92)', cor: '#111', px: 22 });
  x.textAlign = 'left'; x.textBaseline = 'alphabetic';
  const sombra = () => { x.shadowColor = 'rgba(0,0,0,0.55)'; x.shadowBlur = 18; };
  const bloco = (txt, y, px) => { x.font = `${px}px InterAGX`; const w = x.measureText(txt).width; x.fillStyle = OURO; x.fillRect(46, y - px * 0.86, w + 30, px * 1.05); x.fillStyle = '#fff'; x.fillText(txt, 61, y); };
  const branco = (txt, y, px, min = 44) => { x.save(); sombra(); caber(x, txt, 'InterAGX', W - 112, px, min); x.fillStyle = '#fff'; x.fillText(txt, 56, y); x.restore(); };
  const det = `${d.quartos ? d.quartos + (d.quartos > 1 ? ' QUARTOS' : ' QUARTO') : ''}${d.area ? ' · ' + Math.round(d.area) + ' M²' : ''}${d.vagas ? ' · ' + d.vagas + (d.vagas > 1 ? ' VAGAS' : ' VAGA') : ''}`;
  if (d.modelo === 'chute') {
    branco('QUANTO CUSTA', H - 430, 104); branco('ESSA CASA?', H - 300, 150);
    bloco('CHUTA NOS COMENTÁRIOS', H - 190, 56);
    espacado(x, `${det}  ·  ${d.bairroCurto}`.toUpperCase(), 22, '#fff', 3, 58, H - 112);
    espacado(x, 'A RESPOSTA ESTÁ NO ÚLTIMO SLIDE  →', 22, OURO, 5, 58, H - 70, 'left', 'InterAGX');
  } else if (d.modelo === 'bolso') {
    branco('ESSA CASA', H - 430, 120); branco('CABE NO SEU BOLSO?', H - 310, 100);
    bloco(`${det}`, H - 200, 50);
    espacado(x, `${d.condo || d.bairroCurto} · ${d.cidade}`.toUpperCase(), 22, '#fff', 3, 58, H - 112);
    espacado(x, 'ARRASTE E DESCUBRA  →', 22, OURO, 5, 58, H - 70, 'left', 'InterAGX');
  } else {
    branco(`${det.replace(/^ · /, '')}`, H - 470, 58); branco(d.linha2 || 'EM CONDOMÍNIO', H - 360, 112);
    bloco(milhar(d.preco), H - 215, 150);
    espacado(x, `${d.condo || d.bairroCurto} · ${d.cidade}`.toUpperCase(), 22, '#fff', 3, 58, H - 112);
    espacado(x, 'ARRASTE E VEJA POR DENTRO  →', 22, OURO, 5, 58, H - 70, 'left', 'InterAGX');
  }
  return c.encode('jpeg', 92);
}

// 26/12/2026: LINHA PRIME (pedido do Jackson: 3 vezes ao dia, produtos prime "com linhas prime"). Dourado, serifada e moldura fina.
const PRIME = '#d8b56a';
function molduraPrime(x) {
  x.strokeStyle = PRIME; x.lineWidth = 2; x.strokeRect(30, 30, W - 60, H - 60);
  x.lineWidth = 1; x.globalAlpha = 0.55; x.strokeRect(42, 42, W - 84, H - 84); x.globalAlpha = 1;
  for (const [cx, cy] of [[30, 30], [W - 30, 30], [30, H - 30], [W - 30, H - 30]]) { x.fillStyle = PRIME; x.beginPath(); x.arc(cx, cy, 5, 0, 7); x.fill(); }
}
function seloPrime(x, y) {
  x.textAlign = 'center'; espacado(x, 'PRIME', 30, PRIME, 16, W / 2, y, 'center', 'InterAGX');
  x.fillStyle = PRIME; x.fillRect(W / 2 - 300, y - 11, 170, 2); x.fillRect(W / 2 + 130, y - 11, 170, 2);
}
async function capaPrime(d) {
  const c = createCanvas(W, H); const x = c.getContext('2d');
  cover(x, await loadImage(d.foto), 0, 0, W, H);
  const gt = x.createLinearGradient(0, 0, 0, 300); gt.addColorStop(0, 'rgba(6,8,12,0.78)'); gt.addColorStop(1, 'rgba(6,8,12,0)'); x.fillStyle = gt; x.fillRect(0, 0, W, 300);
  const gb = x.createLinearGradient(0, H * 0.42, 0, H); gb.addColorStop(0, 'rgba(6,8,12,0)'); gb.addColorStop(0.55, 'rgba(6,8,12,0.82)'); gb.addColorStop(1, 'rgba(6,8,12,0.96)'); x.fillStyle = gb; x.fillRect(0, H * 0.42, W, H * 0.58);
  molduraPrime(x); seloPrime(x, 118);
  x.textAlign = 'center'; x.textBaseline = 'alphabetic';
  x.fillStyle = '#fff'; x.font = caber(x, d.tipo, 'LoraAG', 900, 76, 44) + 'px LoraAG'; x.fillText(d.tipo, W / 2, H - 440);
  espacado(x, `${d.condo || d.bairro} · ${d.cidade}`.toUpperCase(), 24, 'rgba(255,255,255,0.9)', 5, W / 2, H - 384, 'center');
  x.fillStyle = PRIME; x.fillRect(W / 2 - 60, H - 350, 120, 2);
  x.textAlign = 'center';
  x.fillStyle = PRIME; x.font = caber(x, d.precoTxt, 'LoraAG', 900, 118, 70) + 'px LoraAG';
  x.save(); x.shadowColor = 'rgba(0,0,0,0.6)'; x.shadowBlur = 20; x.fillText(d.precoTxt, W / 2, H - 228); x.restore();
  espacado(x, d.ficha.toUpperCase(), 24, '#fff', 5, W / 2, H - 160, 'center');
  espacado(x, 'ARRASTE E VEJA POR DENTRO  →', 20, PRIME, 6, W / 2, H - 92, 'center', 'InterAGX');
  return c.encode('jpeg', 92);
}
async function fotoPrime(d) {
  const c = createCanvas(W, H); const x = c.getContext('2d');
  cover(x, await loadImage(d.foto), 0, 0, W, H);
  const gb = x.createLinearGradient(0, H - 260, 0, H); gb.addColorStop(0, 'rgba(6,8,12,0)'); gb.addColorStop(1, 'rgba(6,8,12,0.8)'); x.fillStyle = gb; x.fillRect(0, H - 260, W, 260);
  molduraPrime(x);
  espacado(x, 'PRIME', 20, PRIME, 12, 70, H - 82, 'left', 'InterAGX');
  x.textAlign = 'right'; x.fillStyle = '#fff'; x.font = '26px LoraAG'; x.fillText(`${d.n + 1} / ${d.total}`, W - 70, H - 80);
  return c.encode('jpeg', 92);
}
async function fechoPrime(d) {
  const c = createCanvas(W, H); const x = c.getContext('2d');
  const img = await loadImage(d.foto);
  x.save(); x.filter = 'blur(26px)'; cover(x, img, -50, -50, W + 100, H + 100); x.restore();
  x.fillStyle = 'rgba(6,8,12,0.78)'; x.fillRect(0, 0, W, H);
  molduraPrime(x); seloPrime(x, 190);
  x.textAlign = 'center'; x.fillStyle = '#fff'; x.font = caber(x, d.tipo, 'LoraAG', 900, 64, 40) + 'px LoraAG'; x.fillText(d.tipo, W / 2, 360);
  espacado(x, d.local.toUpperCase(), 24, 'rgba(255,255,255,0.9)', 5, W / 2, 420, 'center');
  x.textAlign = 'center';
  x.fillStyle = PRIME; x.font = caber(x, d.precoTxt, 'LoraAG', 900, 120, 70) + 'px LoraAG'; x.fillText(d.precoTxt, W / 2, 610);
  espacado(x, d.ficha.toUpperCase(), 26, '#fff', 5, W / 2, 700, 'center');
  x.fillStyle = PRIME; x.fillRect(W / 2 - 60, 770, 120, 2);
  x.textAlign = 'center';
  x.fillStyle = '#fff'; x.font = '44px LoraAG'; x.fillText('Agende a sua visita', W / 2, 880);
  espacado(x, 'CHAME NO DIRECT', 26, PRIME, 6, W / 2, 950, 'center', 'InterAGX');
  espacado(x, 'WWW.JACKSONPIRES.COM', 22, '#fff', 5, W / 2, 1010, 'center');
  espacado(x, `CÓDIGO ${d.codigo}`, 20, 'rgba(255,255,255,0.7)', 5, W / 2, 1130, 'center');
  espacado(x, `${d.corretor} · CRECI ${d.creci}`.toUpperCase(), 20, 'rgba(255,255,255,0.85)', 4, W / 2, H - 92, 'center');
  return c.encode('jpeg', 92);
}
// 26/12/2026: Jackson quer TODAS as fotos do imovel. O Instagram aceita 10 imagens por carrossel pela postagem automatica,
// entao quando o imovel tem mais fotos, cada slide do miolo vira uma grade com 2 a 6 fotos.
async function gradeLuxo(d) {
  const c = createCanvas(W, H); const x = c.getContext('2d'); const n = d.fotos.length, g = 6;
  x.fillStyle = d.prime ? '#0a0c10' : '#ffffff'; x.fillRect(0, 0, W, H);
  const linhas = n === 1 ? [1] : n === 2 ? [1, 1] : n === 3 ? [1, 2] : n === 4 ? [2, 2] : n === 5 ? [1, 2, 2] : [2, 2, 2];
  const hl = (H - g * (linhas.length - 1)) / linhas.length; let k = 0;
  for (let r = 0; r < linhas.length; r++) {
    const wc = (W - g * (linhas[r] - 1)) / linhas[r];
    for (let col = 0; col < linhas[r]; col++) { try { cover(x, await loadImage(d.fotos[k]), col * (wc + g), r * (hl + g), wc, hl); } catch {} k++; }
  }
  if (d.prime) {
    const gb = x.createLinearGradient(0, H - 200, 0, H); gb.addColorStop(0, 'rgba(6,8,12,0)'); gb.addColorStop(1, 'rgba(6,8,12,0.8)'); x.fillStyle = gb; x.fillRect(0, H - 200, W, 200);
    molduraPrime(x); espacado(x, 'PRIME', 20, PRIME, 12, 70, H - 82, 'left', 'InterAGX');
    x.textAlign = 'right'; x.fillStyle = '#fff'; x.font = '26px LoraAG'; x.fillText(`${d.n + 1} / ${d.total}`, W - 70, H - 80);
  } else { sombraTopo(x); progresso(x, d.n, d.total || 5); }
  return c.encode('jpeg', 92);
}
module.exports = { capaLuxo, capaLuxoV2, fotoLuxo, fechoLuxo, capaPrime, fotoPrime, fechoPrime, gradeLuxo };
