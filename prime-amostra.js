// 26/12/2026: monta UMA amostra da linha PRIME (capa, 2 fotos e fecho) em amostras/prime/. Nao posta nada.
const fs = require('fs'); const path = require('path');
const { capaPrime, fotoPrime, fechoPrime } = require('./luxo');
const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36';
const baixar = async u => { const r = await fetch(u, { headers: { 'User-Agent': UA } }); if (!r.ok) throw new Error('HTTP ' + r.status); return Buffer.from(await r.arrayBuffer()); };
const real = v => 'R$ ' + Math.round(v).toLocaleString('pt-BR');
(async () => {
  const out = path.join(__dirname, 'amostras', 'prime'); fs.mkdirSync(out, { recursive: true });
  let lista, fotosLocais = null;
  if (process.env.LOCAL) { lista = [{ c: 'WD0000', t: 'Casa em Condomínio', v: 1850000, d: 4, s: 4, g: 4, a: 320, br: 'Jardim Exemplo', ci: 'Sorocaba', e: 'Condomínio Exemplo', f: [1, 2, 3, 4, 5, 6, 7, 8] }]; fotosLocais = fs.readFileSync(process.env.LOCAL); }
  else lista = JSON.parse((await baixar('https://www.jacksonpires.com/wd.json')).toString('utf8'));
  const cand = lista.filter(x => /^(Casa|Sobrado) em Condomínio$/.test(x.t) && x.v >= 1200000 && x.v <= 4000000 && x.f && x.f.length >= 8 && x.a >= 200)
    .sort((a, b) => (b.f.length - a.f.length) || (b.v - a.v));
  console.log('candidatas prime:', cand.length);
  for (const x of cand.slice(0, 8)) {
    try {
      const b = fotosLocais ? [fotosLocais, fotosLocais, fotosLocais] : [await baixar(x.f[0]), await baixar(x.f[1]), await baixar(x.f[2])];
      const ficha = [x.s ? `${x.s} suítes` : x.d ? `${x.d} quartos` : '', x.a ? `${Math.round(x.a)} m²` : '', x.g ? `${x.g} vagas` : ''].filter(Boolean).join(' · ');
      const condo = (x.e || '').replace(/^Condom[ií]nio:\s*/i, '').trim();
      const d = { tipo: x.t, condo, bairro: x.br, cidade: x.ci || 'Sorocaba', precoTxt: real(x.v), ficha, codigo: String(x.c), corretor: 'Jackson Pires', creci: '323400', local: `${condo || x.br} · ${x.ci || 'Sorocaba'}` };
      fs.writeFileSync(path.join(out, 'prime-1-capa.jpg'), await capaPrime({ ...d, foto: b[0] }));
      fs.writeFileSync(path.join(out, 'prime-2.jpg'), await fotoPrime({ foto: b[1], n: 1, total: 11 }));
      fs.writeFileSync(path.join(out, 'prime-3.jpg'), await fotoPrime({ foto: b[2], n: 2, total: 11 }));
      fs.writeFileSync(path.join(out, 'prime-4-fecho.jpg'), await fechoPrime({ ...d, foto: b[0] }));
      fs.writeFileSync(path.join(out, 'dados.json'), JSON.stringify({ codigo: x.c, tipo: x.t, preco: x.v, bairro: x.br, fotos: x.f.length }, null, 1));
      console.log('amostra montada com', x.c, real(x.v)); return;
    } catch (e) { console.log('pulei', x.c, e.message); }
  }
  throw new Error('nenhuma amostra montada');
})();
