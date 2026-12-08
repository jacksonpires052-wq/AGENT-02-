// Posta no Instagram um carrossel de VIDEOS (ou imagens) que esta numa pasta de manuais/.
// Uso: IG_TOKEN=... node postar-carrossel-video.js manuais/<pasta>
// Ordem: arquivos slide-*.mp4 / *.jpg em ordem alfabetica. Legenda: legenda.txt. Resultado: publicado.json.
const fs = require('fs'), path = require('path');
const cfg = JSON.parse(fs.readFileSync(path.join(__dirname, 'config.nuvem.json'), 'utf8')).instagram;
const V = cfg.versao || 'v26.0', ID = cfg.id, TOKEN = process.env.IG_TOKEN;
const API = `https://graph.facebook.com/${V}`;
const esperar = ms => new Promise(r => setTimeout(r, ms));
const log = (...a) => console.log(new Date().toISOString().slice(11, 19), ...a);
async function ig(m, rota, p = {}) {
  const corpo = new URLSearchParams({ ...p, access_token: TOKEN });
  const r = await fetch(m === 'GET' ? `${API}${rota}?${corpo}` : `${API}${rota}`, { method: m, body: m === 'GET' ? undefined : corpo });
  const j = await r.json().catch(() => ({}));
  if (!r.ok || j.error) throw new Error('Instagram: ' + ((j.error && (j.error.error_user_msg || j.error.message)) || r.status));
  return j;
}
async function aguardar(c, vezes = 80) {
  for (let i = 0; i < vezes; i++) {
    const s = await ig('GET', `/${c}`, { fields: 'status_code,status' });
    if (s.status_code === 'FINISHED') return;
    if (s.status_code === 'ERROR' || s.status_code === 'EXPIRED') throw new Error(`Midia recusada (${s.status_code}): ${s.status || ''}`);
    await esperar(5000);
  }
  throw new Error('Instagram demorou demais para processar');
}
(async () => {
  const pasta = process.argv[2];
  if (fs.existsSync(path.join(pasta, 'publicado.json'))) { log('Ja publicado, nada a fazer.'); return; }
  const arqs = fs.readdirSync(pasta).filter(f => /\.(mp4|jpg|jpeg)$/i.test(f)).sort();
  const legenda = fs.readFileSync(path.join(pasta, 'legenda.txt'), 'utf8').trim();
  if (arqs.length < 2 || arqs.length > 10) throw new Error('Carrossel precisa de 2 a 10 arquivos, achei ' + arqs.length);
  const filhos = [];
  for (const a of arqs) {
    const buf = fs.readFileSync(path.join(pasta, a));
    if (/\.mp4$/i.test(a)) {
      const c = await ig('POST', `/${ID}/media`, { media_type: 'VIDEO', is_carousel_item: 'true', upload_type: 'resumable' });
      const r = await fetch(`https://rupload.facebook.com/ig-api-upload/${V}/${c.id}`, { method: 'POST', headers: { Authorization: `OAuth ${TOKEN}`, offset: '0', file_size: String(buf.length) }, body: buf });
      const j = await r.json().catch(() => ({}));
      if (!r.ok || j.success === false) throw new Error('Falha ao enviar ' + a + ': ' + JSON.stringify(j).slice(0, 300));
      log('Enviado', a, '->', c.id); filhos.push(c.id);
    } else throw new Error('Imagem local precisa de URL publica; use so videos aqui.');
  }
  for (const f of filhos) { await aguardar(f); log('Pronto', f); }
  const car = (await ig('POST', `/${ID}/media`, { media_type: 'CAROUSEL', children: filhos.join(','), caption: legenda })).id;
  await aguardar(car);
  const pub = await ig('POST', `/${ID}/media_publish`, { creation_id: car });
  let link = ''; try { link = (await ig('GET', `/${pub.id}`, { fields: 'permalink' })).permalink; } catch {}
  fs.writeFileSync(path.join(pasta, 'publicado.json'), JSON.stringify({ id: pub.id, link, data: new Date().toISOString() }, null, 2));
  log('POSTADO:', link || pub.id);
})().catch(e => { console.error('ERRO:', e.message); process.exit(1); });
