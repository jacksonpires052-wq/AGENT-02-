// Agente 03 (desde 13/11/2026): as notícias saem SÓ como story.
// Cada disparo do relógio publica UM story da fila: stories/<AAAA-MM-DD-NN-assunto>/ com story.jpg e o arquivo vazio 'fila'.
// Sai primeiro o de hoje, em ordem do nome; sem nenhum de hoje, o mais antigo da fila. Guarda o que saiu em publicado.json e nunca repete.
const fs = require('fs');
const path = require('path');
const { execSync } = require('child_process');

const VERSAO = 'v26.0';
const CONTA = '17841477285975541';
const REPO = 'jacksonpires052-wq/AGENT-02-';
const TOKEN = process.env.IG_TOKEN;
const PASTA = path.join(__dirname, '..', 'stories');
const esperar = ms => new Promise(r => setTimeout(r, ms));

async function ig(metodo, rota, params = {}) {
  const corpo = new URLSearchParams({ ...params, access_token: TOKEN });
  const base = `https://graph.facebook.com/${VERSAO}${rota}`;
  const r = await fetch(metodo === 'GET' ? `${base}?${corpo}` : base, { method: metodo, body: metodo === 'GET' ? undefined : corpo });
  const j = await r.json().catch(() => ({}));
  if (!r.ok || j.error) throw new Error(`Instagram: ${(j.error && (j.error.error_user_msg || j.error.message)) || r.status}`);
  return j;
}

function resumo(t) { console.log(t); if (process.env.GITHUB_STEP_SUMMARY) fs.appendFileSync(process.env.GITHUB_STEP_SUMMARY, t + '\n'); }

async function main() {
  if (!TOKEN) throw new Error('Falta o segredo IG_TOKEN');
  if (!fs.existsSync(PASTA)) return resumo('Fila de stories vazia (sem pasta stories/).');
  const lerPub = d => { try { return JSON.parse(fs.readFileSync(path.join(PASTA, d, 'publicado.json'), 'utf8')); } catch { return {}; } };
  const fila = fs.readdirSync(PASTA).sort().filter(d =>
    fs.existsSync(path.join(PASTA, d, 'fila')) && fs.existsSync(path.join(PASTA, d, 'story.jpg')) && !lerPub(d).story);
  if (!fila.length) return resumo('Fila de stories vazia: nenhuma notícia esperando.');
  // Melhoria contínua 28/11: sai primeiro o story de HOJE (data de Brasília no nome da pasta). Sobra de dia anterior
  // só sai se não houver nenhum de hoje (serve de reserva). Evita boletim velho no lugar do boletim do dia.
  const hojeSP = new Date(Date.now() - 3 * 3600e3).toISOString().slice(0, 10);
  const deHoje = fila.filter(x => x.startsWith(hojeSP + '-'));
  const d = (deHoje.length ? deHoje : fila)[0];
  resumo(`Fila: ${fila.length} story(s), ${deHoje.length} de hoje (${hojeSP}). Publicando agora: ${d}`);

  const raw = f => `https://raw.githubusercontent.com/${REPO}/main/stories/${encodeURIComponent(d)}/${f}`;
  // Desde 20/11: se houver story.mp4 (versão animada), tenta o vídeo; se o Instagram recusar, cai para o story.jpg.
  async function container(params, tentativas) {
    const c = await ig('POST', `/${CONTA}/media`, { media_type: 'STORIES', ...params });
    // Melhoria contínua 24/11: logo depois de criar, o Instagram às vezes responde "Object ... does not exist"
    // na consulta de status (aconteceu no story 02 de 24/11 e o vídeo caiu pra imagem). Agora essa consulta
    // tenta de novo até 5 vezes antes de desistir. Só a CONSULTA é repetida; nada é publicado duas vezes.
    let errosConsulta = 0;
    for (let t = 0; t < tentativas; t++) {
      let s;
      try { s = await ig('GET', `/${c.id}`, { fields: 'status_code,status' }); }
      catch (e) {
        if (++errosConsulta > 5) throw e;
        resumo(`Consulta de status falhou (${errosConsulta}/5): ${e.message}. Tentando de novo.`);
        await esperar(4000); continue;
      }
      if (s.status_code === 'FINISHED') return c;
      if (s.status_code === 'ERROR' || s.status_code === 'EXPIRED') throw new Error(`Instagram recusou: ${s.status || s.status_code}`);
      await esperar(3000);
    }
    throw new Error('Instagram demorou demais para processar');
  }
  let c, tipo = 'imagem';
  if (fs.existsSync(path.join(PASTA, d, 'story.mp4'))) {
    try { c = await container({ video_url: raw('story.mp4') }, 60); tipo = 'vídeo'; }
    catch (e) { resumo(`Vídeo não passou (${e.message}). Publicando a imagem.`); }
  }
  if (!c) c = await container({ image_url: raw('story.jpg') }, 60);
  const pub = await ig('POST', `/${CONTA}/media_publish`, { creation_id: c.id });
  let link = '';
  try { link = (await ig('GET', `/${pub.id}`, { fields: 'permalink' })).permalink; } catch {}
  const reg = { story: { id: pub.id, link, tipo, data: new Date().toISOString() } };
  fs.writeFileSync(path.join(PASTA, d, 'publicado.json'), JSON.stringify(reg, null, 2));
  resumo(`STORY POSTADO: ${d} | ${link || pub.id} | ${tipo}`);

  if (process.env.GITHUB_ACTIONS) {
    const sh = cmd => execSync(cmd, { stdio: 'inherit' });
    sh('git config user.name "Agente 03" && git config user.email "agente03@users.noreply.github.com"');
    sh(`git add stories && git commit -q -m "story postado ${d}"`);
    for (let i = 1; i <= 8; i++) {
      try { sh('git pull -q --rebase origin main && git push -q'); return; } catch { execSync(`sleep ${i * 5}`); }
    }
    throw new Error('Story postado, mas não consegui gravar o registro no GitHub (risco de repetir).');
  }
}
main().catch(e => { resumo(`ERRO: ${e.message}`); process.exit(1); });
