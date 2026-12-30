// AGENTE 02 - posta imoveis da AE Patrimonio no Instagram do Jackson Pires
// Uso:
//   node agente02.js            -> faixa da hora atual, monta e POSTA
//   node agente02.js --teste    -> monta as imagens e a legenda, NAO posta
//   node agente02.js --faixa 2  -> forca a faixa (1 a 4)
//   node agente02.js --checar   -> confere se os acessos do Instagram e do GitHub funcionam
const fs = require('fs');
const path = require('path');
const { capa, capaSeta, foto, quadroVertical } = require('./capa');
const { montarReel } = require('./reel');
const { fachadaPrimeiro, fachadaOuNada, notaFachada } = require('./fachada');
const { capaLuxo, capaLuxoV2, fotoLuxo, fechoLuxo, capaPrime, fotoPrime, fechoPrime, gradeLuxo } = require('./luxo');

const DIR = __dirname;
const CONFIG = path.join(DIR, 'config.json');
const ESTADO = path.join(DIR, 'dados', 'estado.json');
const POSTADOS = path.join(DIR, 'dados', 'postados.json');
const LOG = path.join(DIR, 'dados', 'agente02.log');
const POSTS = path.join(DIR, 'posts');
const VIDEOS = path.join(DIR, 'saida');
const AE = 'https://aepatrimonio.com.br';
const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0 Safari/537.36';

const args = process.argv.slice(2);
const TESTE_MANUAL = args.includes('--teste');
let TESTE = TESTE_MANUAL;
const CHECAR = args.includes('--checar');
const formatoBruto = args.includes('--formato') ? args[args.indexOf('--formato') + 1] : null;
// POST DE LUXO: casas de 400 a 600 mil, carrossel de 9 imagens (8 fotos + preco). Desde 11/12/2026 so MONTA: o Jackson aprova antes de postar
const LUXO = args.includes('--luxo') || formatoBruto === 'luxo';
const formatoArg = LUXO ? 'post' : formatoBruto;
const LUXO_MIN = 80000; // 26/12/2026: tudo do site ate R$ 600 mil (piso so para nao pegar aluguel). Antes 400000; // 13/12/2026: ate R$ 700 mil (Jackson). Piso baixou de 500 para 400 mil porque so restavam 2 casas na faixa 500-700
const LUXO_MAX = 600000; // 23/12/2026: Jackson pediu casas lindas ate R$ 600 mil, da WD
const faixaArg = args.includes('--faixa') ? parseInt(args[args.indexOf('--faixa') + 1], 10) : null;

fs.mkdirSync(path.join(DIR, 'dados'), { recursive: true });
fs.mkdirSync(POSTS, { recursive: true });

function log(...m) {
  const linha = `[${new Date().toLocaleString('pt-BR', { timeZone: 'America/Sao_Paulo' })}] ${m.join(' ')}`;
  console.log(linha);
  fs.appendFileSync(LOG, linha + '\n');
}
const lerJson = (f, padrao) => { try { return JSON.parse(fs.readFileSync(f, 'utf8')); } catch { return padrao; } };
const salvarJson = (f, o) => fs.writeFileSync(f, JSON.stringify(o, null, 2));
const esperar = ms => new Promise(r => setTimeout(r, ms));
const _fetch = global.fetch;
global.fetch = async (url, op) => {
  for (let t = 1; ; t++) {
    try { return await _fetch(url, op); }
    catch (e) {
      const host = (() => { try { return new URL(url).host; } catch { return String(url).slice(0, 40); } })();
      const causa = e.cause ? (e.cause.code || e.cause.message || String(e.cause)) : e.message;
      if (t >= 3) throw new Error(`sem conexão com ${host} (${causa})`);
      log(`Falha de rede com ${host} (${causa}), tentando de novo...`); await esperar(3000 * t);
    }
  }
};

const NUVEM = !!process.env.GITHUB_ACTIONS;
const cfg = lerJson(CONFIG, null) || lerJson(path.join(DIR, 'config.nuvem.json'), null);
if (cfg && process.env.IG_TOKEN) cfg.instagram.token = process.env.IG_TOKEN.trim();
const REPO = process.env.GITHUB_REPOSITORY || (cfg && cfg.github ? `${cfg.github.usuario}/${cfg.github.repositorio}` : '');
const RAMO = process.env.GITHUB_REF_NAME || 'main';
const linkPublico = (cod, n) => `https://raw.githubusercontent.com/${REPO}/${RAMO}/posts/${cod}/${n}`;
function saida(k, v) { if (process.env.GITHUB_OUTPUT) fs.appendFileSync(process.env.GITHUB_OUTPUT, `${k}=${v}\n`); }
function resumo(t) { if (process.env.GITHUB_STEP_SUMMARY) fs.appendFileSync(process.env.GITHUB_STEP_SUMMARY, t + '\n'); }
if (!cfg) { log('ERRO: config.json nao encontrado. Copie config.exemplo.json para config.json e preencha.'); process.exit(1); }
const estado = lerJson(ESTADO, {});
const postados = lerJson(POSTADOS, []);

// ---------------------------------------------------------------- site da AE
let cookies = {};
function guardarCookies(r) {
  const lista = typeof r.headers.getSetCookie === 'function' ? r.headers.getSetCookie() : (r.headers.get('set-cookie') || '').split(/,(?=\s*\w+=)/);
  for (const c of lista) { const [kv] = c.split(';'); const i = kv.indexOf('='); if (i > 0) cookies[kv.slice(0, i).trim()] = kv.slice(i + 1).trim(); }
}
async function pegar(url, tipo = 'text') {
  for (let t = 1; t <= 3; t++) {
    try {
      const r = await fetch(url, { headers: { 'User-Agent': UA, 'Accept-Language': 'pt-BR,pt;q=0.9', Cookie: Object.entries(cookies).map(([k, v]) => `${k}=${v}`).join('; ') }, redirect: 'manual' });
      guardarCookies(r);
      if (r.status >= 300 && r.status < 400 && r.headers.get('location')) return pegar(new URL(r.headers.get('location'), url).href, tipo);
      if (!r.ok) throw new Error('HTTP ' + r.status);
      return tipo === 'buffer' ? Buffer.from(await r.arrayBuffer()) : await r.text();
    } catch (e) { if (t === 3) throw e; await esperar(2000 * t); }
  }
}

async function buscar(faixa, pagina) {
  const base = `${AE}/venda/residencial_comercial/${cfg.cidade}/`;
  const q = `?finalidade=venda&dormitorios[]=${faixa.quartos}&valorvenda=${faixa.min},${faixa.max}&ordenar=${cfg.ordem || 'relevancia'}&pagina=${pagina}`;
  let h = await pegar(base + q);
  if (h.length < 2000) { // o site guarda o filtro e manda pra pagina limpa
    const destino = (h.match(/location\.assign\('([^']+)'/) || [])[1] || base;
    h = await pegar(destino);
  }
  const vistos = new Set(); const lista = [];
  for (const m of h.matchAll(/\/imovel\/(\d+)\/[a-z0-9\-]+\//g)) {
    if (!vistos.has(m[1])) { vistos.add(m[1]); lista.push({ codigo: m[1], url: AE + m[0] }); }
  }
  const total = parseInt(((h.match(/Encontramos\s*([\d\.]+)/) || [])[1] || '0').replace(/\./g, ''), 10);
  return { lista, total };
}

// Casas de luxo: primeiro casa em condominio, depois casa comum (so se faltar)
async function buscarLuxo(pagina, tipoUrl) {
  const base = `${AE}/venda/${tipoUrl}/${cfg.cidade}/`;
  const q = `?finalidade=venda&valorvenda=${LUXO_MIN},${LUXO_MAX}&ordenar=${cfg.ordem || 'relevancia'}&pagina=${pagina}`;
  let h = await pegar(base + q);
  if (h.length < 2000) { const destino = (h.match(/location\.assign\('([^']+)'/) || [])[1] || base; h = await pegar(destino); }
  const vistos = new Set(); const lista = [];
  for (const m of h.matchAll(/\/imovel\/(\d+)\/[a-z0-9\-]+\//g)) if (!vistos.has(m[1])) { vistos.add(m[1]); lista.push({ codigo: m[1], url: AE + m[0] }); }
  const total = parseInt(((h.match(/Encontramos\s*([\d\.]+)/) || [])[1] || '0').replace(/\./g, ''), 10);
  return { lista, total };
}
// 13/12: gancho escolhido pelo Jackson (opcao 2): "Casa com <destaque> por menos do que voce imagina"
function linkSite(codigo) { return `www.jacksonpires.com/#/imovel/${String(codigo).replace(/^MH/, '')}`; }
// 30/12/2026: toda legenda sai com todas as informacoes do anuncio (pedido do Jackson)
const { enriquecer, legendaCompleta } = require('./detalhes');
function tagsDe(im) {
  const t = im.tipo || 'Casa';
  return [/condom/i.test(t) ? '#casaemcondominio' : /apart/i.test(t) ? '#apartamentoavenda' : /terreno|lote/i.test(t) ? '#terrenoavenda' : '#casaavenda', '#casapropria', hashtag(cidadeCerta(im.cidade)), hashtag(im.bairro), '#imoveissorocaba'].filter((x, i, l) => x.length > 2 && l.indexOf(x) === i).slice(0, 5);
}
const legendaTudo = (im, extra = {}) => legendaCompleta(im, { cidade: cidadeCerta(im.cidade), link: linkSite(im.codigo), corretor: cfg.corretor, creci: cfg.creci, tags: tagsDe(im), ...extra });
function destaqueGancho(im) {
  const d = ((im.descricao || '') + ' ' + (im.titulo || '')).toLowerCase();
  if (/piscina (privativa|na casa|no quintal)|com piscina privativa/.test(d)) return 'piscina';
  // piscina so do condominio: nao pode dizer "casa com piscina" (13/12, 796857)
  if (/piscina/.test(d)) return 'piscina no condomínio';
  if (/gourmet|churrasqueira/.test(d)) return 'espaço gourmet';
  if (im.suites > 1) return `${im.suites} suítes`;
  if (im.suites === 1) return 'suíte';
  return 'condomínio fechado';
}
// nota de "casa mais linda": lazer, suites, area, condominio e quantidade de fotos
function notaBeleza(im) {
  const d = (im.descricao || '').toLowerCase();
  let n = 0;
  if (/piscina/.test(d)) n += 3;
  if (/gourmet|churrasqueira/.test(d)) n += 1;
  if (/jardim|paisag|[áa]rea verde|bosque|lago/.test(d)) n += 1;
  if (/condom[ií]nio/.test((im.tipo + ' ' + im.titulo).toLowerCase()) || im.condominio > 0) n += 3;
  n += Math.min(im.suites || 0, 4);
  n += Math.min((im.area || 0) / 100, 4);
  n += im.fotos.length >= 15 ? 1 : 0;
  if (im.preco) n += Math.max(0, Math.min((im.preco - 400000) / 150000, 2)); // mais perto do teto costuma ser mais bonita
  return Math.round(n * 10) / 10;
}

const entidades = s => s.replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&').replace(/&quot;/g, '"').replace(/&#0?39;/g, "'")
  .replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&#(\d+);/g, (m, n) => String.fromCharCode(+n));
const semTags = s => entidades(s.replace(/<(script|style|svg|noscript)[\s\S]*?<\/\1>/gi, ' ').replace(/<br\s*\/?>/gi, '\n').replace(/<[^>]+>/g, '\n'))
  .split('\n').map(l => l.replace(/\s+/g, ' ').trim()).filter(Boolean).join('\n');
const num = s => parseFloat(String(s).replace(/\./g, '').replace(',', '.'));
const tituloCaso = s => s.toLowerCase().replace(/(^|\s|-)(\S)/g, (m, a, b) => a + b.toUpperCase())
  .replace(/\b(De|Da|Do|Das|Dos|E|Em)\b/g, w => w.toLowerCase()).replace(/^./, c => c.toUpperCase());

async function lerImovel(item) {
  const h = await pegar(item.url);
  const i = h.indexOf('<h1');
  if (i < 0) throw new Error('pagina sem titulo');
  const topo = h.slice(i, i + 4000);
  const titulo = semTags((topo.match(/<h1[^>]*>([\s\S]*?)<\/h1>/) || [])[1] || '');
  const condo = semTags((topo.match(/<\/h1>\s*<h3[^>]*>([\s\S]*?)<\/h3>/) || [])[1] || '');
  const local = semTags((topo.match(/<\/h[13]>\s*<p[^>]*>([\s\S]*?)<\/p>/) || [])[1] || '').replace(/\n/g, ' ');
  const [bairro, cidadeUf] = local.split(/\s+-\s+/);
  const cidade = (cidadeUf || 'Sorocaba').replace(/\s*\/\s*\w+$/, '').trim();

  let texto = semTags(h);
  const ini = texto.indexOf(titulo.split('\n')[0]);
  texto = texto.slice(ini >= 0 ? ini : 0);
  const fim = texto.search(/INDICADOS PARA VOC|RECEBER CONTATO POR/);
  const main = fim > 0 ? texto.slice(0, fim) : texto.slice(0, 6000);

  const preco = num((main.match(/Venda\s*R\$\s*([\d\.]+,\d\d)/) || [])[1] || 'NaN');
  const condominio = num((main.match(/Condom[ií]nio\s*R\$\s*([\d\.]+,\d\d)/) || [])[1] || 'NaN');
  const pegaN = re => { const m = main.match(re); return m ? parseInt(m[1], 10) : 0; };
  const quartos = pegaN(/\n(\d+)\nQuartos?\n/i) || pegaN(/(\d+)\s*Quartos?/i);
  const suites = pegaN(/\n(\d+)\nSu[ií]tes?\n/i);
  const banheiros = pegaN(/\n(\d+)\nBanheiros?\n/i);
  const vagas = pegaN(/\n(\d+)\nVagas?\n/i);
  const am = main.match(/([\d\.,]+)\s*m\s*²?\s*\n?\s*2?\s*\n?\s*(Privativos|Totais|Constru[ií]dos|[ÚU]teis|Terreno)/i);
  const area = am ? Math.round(num(am[1])) : 0;
  const areaTipo = am ? am[2].toLowerCase() : '';
  const descIni = main.search(/Privativos|Totais|Constru[ií]dos|Vagas?\n/i);
  const descricao = main.slice(descIni > 0 ? descIni : 0).split(/Quer saber|\+ DETALHES|RECEBER CONTATO/)[0];

  const fotos = [];
  for (const m of h.matchAll(new RegExp(`https://[^"'\\s)]+/${item.codigo}/[^"'\\s)]+\\.(?:webp|jpe?g|png)`, 'gi'))) if (!fotos.includes(m[0])) fotos.push(m[0]);

  const tipo = tituloCaso((titulo.match(/^([^\d]+?)\s+\d/) || [, titulo.split(' ')[0]])[1]);
  return {
    codigo: item.codigo, url: item.url, titulo, tipo,
    condo: condo ? tituloCaso(condo) : '', bairro: tituloCaso(bairro || ''), cidade: tituloCaso(cidade),
    preco, condominio, quartos, suites, banheiros, vagas, area, areaTipo, descricao, fotos
  };
}

// ---------------------------------------------------------------- textos
function precoCurto(v) {
  if (v >= 1e6) return 'R$ ' + (v / 1e6).toFixed(2).replace(/\.?0+$/, '').replace('.', ',') + (v >= 2e6 ? ' milhões' : ' milhão');
  return 'R$ ' + (v / 1000).toFixed(1).replace(/\.0$/, '').replace('.', ',') + ' mil';
}
const real = v => 'R$ ' + Math.round(v).toLocaleString('pt-BR');
const plural = (n, s, p) => `${n} ${n === 1 ? s : p}`;
const LAZER = [['piscina', 'piscina'], ['salão de festas|salao de festas', 'salão de festas'], ['playground', 'playground'], ['churrasqueira', 'churrasqueira'],
  ['academia|fitness', 'academia'], ['\\bquadras?\\b(?! ?metros)', 'quadra'], ['\\bpet\\b|pet place', 'espaço pet'], ['gourmet', 'espaço gourmet'], ['brinquedoteca', 'brinquedoteca'], ['portaria 24', 'portaria 24h']];

// Cidades da região com a grafia oficial (o site às vezes vem sem acento)
const CIDADES = { 'aracoiaba da serra': 'Araçoiaba da Serra', 'votorantim': 'Votorantim', 'salto de pirapora': 'Salto de Pirapora', 'ipero': 'Iperó',
  'tatui': 'Tatuí', 'itu': 'Itu', 'porto feliz': 'Porto Feliz', 'boituva': 'Boituva', 'piedade': 'Piedade', 'pilar do sul': 'Pilar do Sul',
  'capela do alto': 'Capela do Alto', 'aluminio': 'Alumínio', 'mairinque': 'Mairinque', 'sao roque': 'São Roque', 'sarapui': 'Sarapuí', 'sorocaba': 'Sorocaba' };
const semAcento = s => s.normalize('NFD').replace(/[̀-ͯ]/g, '');
const cidadeCerta = c => CIDADES[semAcento(c).toLowerCase().trim()] || c;
const hashtag = s => '#' + semAcento(s).replace(/[^a-zA-Z0-9]/g, '').toLowerCase();
const lista = l => l.length > 1 ? l.slice(0, -1).join(', ') + ' e ' + l[l.length - 1] : (l[0] || '');

// Legenda escrita na norma culta: "em uma" (não "numa"), "para" (não "pra"),
// sem pronome no começo da frase, concordância de gênero pelo tipo do imóvel.
function legenda(im) {
  const d = im.descricao.toLowerCase();
  const lazer = LAZER.filter(([re]) => new RegExp(re).test(d)).map(([, n]) => n).slice(0, 4);
  const tipo = im.tipo.trim();
  const tipoMin = tipo.toLowerCase();
  const fem = /^(casa|cobertura|chácara|chacara|kitnet|kitinete|sala|loja|área|area|edícula|edicula)/.test(tipoMin);
  const semQuartos = /^(terreno|lote|sala|loja|galpão|galpao|área|area|ponto)/.test(tipoMin) || !im.quartos;
  const um = fem ? 'uma' : 'um', este = fem ? 'esta' : 'este';
  const cidade = cidadeCerta(im.cidade);
  const desc = semQuartos ? (im.area ? `de ${im.area} m²` : '') : `de ${plural(im.quartos, 'quarto', 'quartos')}`;
  const tipoDesc = [tipoMin, desc].filter(Boolean).join(' ');
  const Tipo = tipoMin.replace(/^./, c => c.toUpperCase());
  const ganchos = [
    `${[Tipo, desc].filter(Boolean).join(' ')} em ${cidade} por ${precoCurto(im.preco)} 🏡`,
    `Por ${precoCurto(im.preco)}, ${um} ${tipoDesc} em ${cidade} 🔑`,
    `Veja ${este} ${tipoDesc} em ${cidade} por ${precoCurto(im.preco)} 👀`
  ];
  const g = ganchos[(postados.length) % ganchos.length];
  const condoOk = im.condo && im.condo.toLowerCase() !== im.bairro.toLowerCase();
  const condoTxt = condoOk ? (/^(condom|residencial|resid\.)/i.test(im.condo) ? im.condo : `condomínio ${im.condo}`) : '';
  const onde = condoTxt ? `Fica no ${condoTxt}, no bairro ${im.bairro}.` : `Fica no bairro ${im.bairro}.`;
  const extra = /cadeira de rodas|cadeirante|acessibilidade/.test(d) ? ` O imóvel foi pensado para quem usa cadeira de rodas.` : '';
  const itens = [];
  if (im.area) itens.push(`✅ ${im.area} m² ${/priv/.test(im.areaTipo) ? 'privativos' : /terreno/.test(im.areaTipo) ? 'de terreno' : /constru/.test(im.areaTipo) ? 'construídos' : 'no total'}`);
  const comodos = [];
  if (!semQuartos) comodos.push(plural(im.quartos, 'quarto', 'quartos'));
  if (im.suites) comodos.push(plural(im.suites, 'suíte', 'suítes'));
  if (im.banheiros) comodos.push(plural(im.banheiros, 'banheiro', 'banheiros'));
  if (im.vagas) comodos.push(plural(im.vagas, 'vaga', 'vagas'));
  if (comodos.length) itens.push('✅ ' + lista(comodos));
  if (lazer.length) itens.push('✅ ' + lista(lazer).replace(/^./, c => c.toUpperCase()));
  if (im.condominio > 0) itens.push(`✅ Condomínio de ${real(im.condominio)}`);
  const base = /apartamento/.test(tipoMin) ? 'apartamento' : /casa/.test(tipoMin) ? 'casa' : tipoMin.split(' ')[0];
  const tags = ['#imoveissorocaba', hashtag(base + 'sorocaba'), '#sorocaba', hashtag(im.bairro), '#corretordeimoveis']
    .filter((t, i, a) => t.length > 2 && a.indexOf(t) === i).slice(0, 5);
  return [
    g, '', onde + extra, '', ...itens, '',
    `💰 ${real(im.preco)}`, `📌 Código ${im.codigo}`, '',
    'Quer visitar ou simular o financiamento? Mande uma mensagem no direct, e eu ajudo você.', '',
    `${cfg.corretor} | Corretor | CRECI ${cfg.creci}`, '', tags.join(' ')
  ].join('\n');
}

// Legenda do post de luxo (norma culta, sem travessao, pergunta que puxa comentario)
function legendaLuxo(im) {
  const d = im.descricao.toLowerCase();
  const lazer = LAZER.filter(([re]) => new RegExp(re).test(d)).map(([, n]) => n).slice(0, 4);
  const cidade = cidadeCerta(im.cidade);
  const emCondo = /condom/i.test(im.tipo) || im.condominio > 0;
  const condoOk = im.condo && im.condo.toLowerCase() !== im.bairro.toLowerCase();
  const onde = condoOk ? `${/^(condom|residencial)/i.test(im.condo) ? im.condo : 'Condomínio ' + im.condo}, bairro ${im.bairro}, ${cidade}.` : `Bairro ${im.bairro}, ${cidade}.`;
  const itens = [];
  if (im.area) itens.push(`✅ ${im.area} m² ${/priv/.test(im.areaTipo) ? 'privativos' : /terreno/.test(im.areaTipo) ? 'de terreno' : /constru/.test(im.areaTipo) ? 'construídos' : 'no total'}`);
  const comodos = [];
  if (im.quartos) comodos.push(plural(im.quartos, 'quarto', 'quartos'));
  if (im.suites) comodos.push(plural(im.suites, 'suíte', 'suítes'));
  if (im.vagas) comodos.push(plural(im.vagas, 'vaga', 'vagas'));
  if (comodos.length) itens.push('✅ ' + lista(comodos));
  if (lazer.length) itens.push('✅ ' + lista(lazer).replace(/^./, c => c.toUpperCase()));
  if (im.condominio > 0) itens.push(`✅ Condomínio de ${real(im.condominio)}`);
  const tipoTxt = im.tipo || 'Casa';
  const g = /condom/i.test(tipoTxt) ? `${im.quartos ? im.quartos + ' quartos em condomínio' : tipoTxt} em ${cidade} por ${real(im.preco)} 👀` : `${tipoTxt}${im.quartos ? ' de ' + plural(im.quartos, 'quarto', 'quartos') : ''} em ${cidade} por ${real(im.preco)} 👀`;
  const tags = [emCondo ? '#casaemcondominio' : /apart/i.test(tipoTxt) ? '#apartamentoavenda' : /terreno/i.test(tipoTxt) ? '#terrenoavenda' : '#casaavenda', '#casapropria', hashtag(cidadeCerta(im.cidade)), hashtag(im.bairro), '#imoveissorocaba'] // 11/12: cidade do imovel (antes sempre #sorocaba)
    .filter((t, i, a) => t.length > 2 && a.indexOf(t) === i).slice(0, 5);
  return [
    g, '', comodos.length ? `${tipoTxt} com ${lista(comodos)}. ${onde}` : `${tipoTxt}. ${onde}`, '',
    ...itens, '',
    'Arraste até o fim para ver o preço.', '',
    `💰 ${real(im.preco)}`, `📌 Código ${im.codigo}`, '',
    'Qual foto você mais gostou? Comente o número 👇', 'Quer visitar? Mande uma mensagem no direct, e eu ajudo você.', '',
    // 16/12: Jackson pediu o link do site em todo post
    `🔗 Mais fotos e detalhes: ${linkSite(im.codigo)} (link na bio)`, '',
    `${cfg.corretor} | Corretor | CRECI ${cfg.creci}`, '', tags.join(' ')
  ].join('\n');
}
// destaques curtos para os slides 2 a 4 (so dado que veio do anuncio)
function destaquesLuxo(im) {
  const d = im.descricao.toLowerCase(); const out = [];
  if (im.suites) out.push({ destaque: plural(im.suites, 'suíte', 'suítes'), sub: im.quartos ? plural(im.quartos, 'quarto', 'quartos') + ' no total' : '' });
  else if (im.quartos) out.push({ destaque: plural(im.quartos, 'quarto', 'quartos'), sub: '' });
  if (im.area) out.push({ destaque: `${im.area} m²`, sub: /priv/.test(im.areaTipo) ? 'de área privativa' : /terreno/.test(im.areaTipo) ? 'de terreno' : /constru/.test(im.areaTipo) ? 'de área construída' : 'de área' });
  if (/piscina/.test(d)) out.push({ destaque: 'Piscina', sub: /gourmet|churrasqueira/.test(d) ? 'e espaço gourmet' : 'para o fim de semana em casa' });
  else if (/gourmet|churrasqueira/.test(d)) out.push({ destaque: 'Espaço gourmet', sub: 'para receber a família' });
  if (im.vagas) out.push({ destaque: plural(im.vagas, 'vaga', 'vagas'), sub: 'na garagem' });
  if (/portaria 24|seguran[çc]a 24/.test(d)) out.push({ destaque: 'Portaria 24h', sub: 'segurança para a família' });
  return out.slice(0, 5); // quem usa filtra (ex.: tira Piscina sem foto) e corta em 3
}
// Nota de cada foto (sem IA): cor, luz e contraste; e quanto tem de agua azul (piscina)
async function notaFoto(buf) {
  const { createCanvas, loadImage } = require('@napi-rs/canvas');
  const img = await loadImage(buf); const w = 64, h = Math.max(1, Math.round(64 * img.height / img.width));
  const c = createCanvas(w, h); const x = c.getContext('2d'); x.drawImage(img, 0, 0, w, h);
  const d = x.getImageData(0, 0, w, h).data; let soma = 0, soma2 = 0, cor = 0, agua = 0, n = 0;
  for (let i = 0; i < d.length; i += 4) {
    const r = d[i], g = d[i + 1], b = d[i + 2], l = (r + g + b) / 3, mx = Math.max(r, g, b), mn = Math.min(r, g, b);
    soma += l; soma2 += l * l; cor += mx ? (mx - mn) / mx : 0; n++;
    const lin = Math.floor(i / 4 / w);
    if (lin > h * 0.5 && b > 120 && g > 100 && b > r + 40 && g > r + 20 && (mx - mn) / mx > 0.35) agua++; // agua so na metade de baixo (ceu azul nao conta)
  }
  const media = soma / n, desvio = Math.sqrt(Math.max(0, soma2 / n - media * media));
  const luz = 1 - Math.abs(media - 140) / 140;
  // 13/12: assinatura 8x8 para nao repetir a mesma foto tirada de angulo quase igual (798818 saiu com 4 churrasqueiras)
  const c8 = createCanvas(8, 8); const x8 = c8.getContext('2d'); x8.drawImage(img, 0, 0, 8, 8);
  const d8 = x8.getImageData(0, 0, 8, 8).data; const ls = []; for (let i = 0; i < d8.length; i += 4) ls.push((d8[i] + d8[i + 1] + d8[i + 2]) / 3);
  const m8 = ls.reduce((a, b) => a + b, 0) / ls.length;
  return { beleza: luz * 0.4 + (cor / n) * 0.8 + Math.min(desvio / 70, 1) * 0.4 + (agua / n) * 0.6, agua: agua / n, sig: ls.map(v => v > m8 ? 1 : 0) };
}
// 11/12/2026 (pedido do Jackson): 8 fotos. A fachada SEMPRE primeiro e depois as 7 mais bonitas entre as 20 primeiras do site, na ordem do site.
// Se o anuncio fala em piscina, a foto com mais agua azul entra (e recebe o destaque "Piscina").
async function escolherFotosLuxo(lista, baixar, temPiscina, n = 7) {
  const resto = lista.slice(1, 21); const notas = [];
  for (const u of resto) { try { notas.push({ u, ...(await notaFoto(await baixar(u))) }); } catch {} }
  let piscina = null;
  if (temPiscina) { const p = [...notas].sort((a, b) => b.agua - a.agua)[0]; if (p && p.agua > 0.05) piscina = p.u; }
  // 11/12: no maximo 3 fotos de fora (ceu/verde) no miolo; o resto mostra a casa por dentro
  for (const x of notas) { try { x.fora = (await notaFachada(await baixar(x.u))) >= 0.08; } catch { x.fora = false; } }
  const ordenadas = [...notas].filter(x => x.u !== piscina).sort((a, b) => b.beleza - a.beleza);
  const escolha = []; let fora = 0;
  const igual = (a, b) => a.sig && b.sig && a.sig.reduce((t, v, i) => t + (v !== b.sig[i] ? 1 : 0), 0) <= 12;
  for (const x of ordenadas) { if (escolha.length >= (piscina ? n - 1 : n)) break; if (escolha.some(y => igual(x, y))) continue; if (x.fora) { if (fora >= 4) continue; fora++; } escolha.push(x); }
  for (const x of ordenadas) { if (escolha.length >= (piscina ? n - 1 : n)) break; if (!escolha.includes(x)) escolha.push(x); }
  const melhores = escolha.map(x => x.u);
  const sel = resto.filter(u => melhores.includes(u) || u === piscina);
  for (const u of resto) { if (sel.length >= n) break; if (!sel.includes(u)) sel.push(u); }
  return { fotos: [lista[0], ...sel.slice(0, n)], piscina };
}

function escolherFotos5(lista) {
  const resto = lista.slice(1);
  const pos = [0.12, 0.38, 0.62, 0.88].map(p => Math.min(resto.length - 1, Math.round(p * (resto.length - 1))));
  const sel = [...new Set(pos)].map(i => resto[i]);
  for (const f of resto) { if (sel.length >= 4) break; if (!sel.includes(f)) sel.push(f); }
  return [lista[0], ...sel.slice(0, 4)];
}

function escolherFotos(lista) {
  const resto = lista.slice(1);
  const pos = [0.15, 0.5, 0.85].map(p => Math.min(resto.length - 1, Math.round(p * (resto.length - 1))));
  const sel = [...new Set(pos)].map(i => resto[i]);
  for (const f of resto) { if (sel.length >= 3) break; if (!sel.includes(f)) sel.push(f); }
  return [lista[0], ...sel.slice(0, 3)];
}

// ---------------------------------------------------------------- GitHub
async function gh(metodo, rota, corpo) {
  const r = await fetch('https://api.github.com' + rota, {
    method: metodo,
    headers: { Authorization: `Bearer ${cfg.github.token}`, 'User-Agent': 'agente02', Accept: 'application/vnd.github+json', 'Content-Type': 'application/json' },
    body: corpo ? JSON.stringify(corpo) : undefined
  });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(`GitHub ${r.status}: ${j.message || ''}`);
  return j;
}
async function subirGithub(caminho, buf) {
  const { usuario, repositorio } = cfg.github;
  let sha;
  try { sha = (await gh('GET', `/repos/${usuario}/${repositorio}/contents/${caminho}`)).sha; } catch {}
  const j = await gh('PUT', `/repos/${usuario}/${repositorio}/contents/${caminho}`, { message: 'post ' + caminho, content: buf.toString('base64'), sha });
  return j.content.download_url;
}

// ---------------------------------------------------------------- Instagram
// login unificado (token de usuario do sistema, nao vence) usa graph.facebook.com
// login do Instagram (apps antigos) usa graph.instagram.com
const UNIFICADO = () => (cfg.instagram.tipo || 'unificado') !== 'instagram';
const IG = () => `https://graph.${UNIFICADO() ? 'facebook' : 'instagram'}.com/${cfg.instagram.versao || 'v26.0'}`;
const token = () => estado.token || cfg.instagram.token;
async function contaInstagram() {
  if (cfg.instagram.id) return { id: cfg.instagram.id, username: cfg.instagram.usuario || '' };
  if (!UNIFICADO()) { const eu = await ig('GET', '/me', { fields: 'user_id,username' }); return { id: eu.user_id || eu.id, username: eu.username }; }
  const tentativas = [
    async () => (await ig('GET', '/me/accounts', { fields: 'instagram_business_account{id,username}' })).data.map(p => p.instagram_business_account).filter(Boolean),
    async () => { const ne = (await ig('GET', '/me', { fields: 'business' })).business; if (!ne) return []; return (await ig('GET', `/${ne.id}/owned_instagram_accounts`, { fields: 'id,username' })).data; },
    async () => (await ig('GET', '/me/instagram_accounts', { fields: 'id,username' })).data
  ];
  for (const t of tentativas) { try { const l = await t(); if (l && l.length) { const c = l.find(a => a.username === cfg.instagram.usuario) || l[0]; return c; } } catch {} }
  throw new Error('Não achei a conta do Instagram ligada a esse token. Coloque o ID da conta em "instagram.id" no config.json.');
}
async function ig(metodo, rota, params = {}) {
  const corpo = new URLSearchParams({ ...params, access_token: token() });
  const url = metodo === 'GET' ? `${IG()}${rota}?${corpo}` : `${IG()}${rota}`;
  const r = await fetch(url, { method: metodo, body: metodo === 'GET' ? undefined : corpo });
  const j = await r.json().catch(() => ({}));
  if (!r.ok || j.error) throw new Error(`Instagram: ${(j.error && (j.error.error_user_msg || j.error.message)) || r.status}`);
  return j;
}
async function renovarToken() {
  if (UNIFICADO()) return; // token de usuario do sistema nao vence
  const ultima = estado.tokenRenovadoEm ? new Date(estado.tokenRenovadoEm) : null;
  if (ultima && (Date.now() - ultima) < 20 * 864e5) return;
  try {
    const r = await fetch(`https://graph.instagram.com/refresh_access_token?grant_type=ig_refresh_token&access_token=${encodeURIComponent(token())}`);
    const j = await r.json();
    if (j.access_token) { estado.token = j.access_token; estado.tokenRenovadoEm = new Date().toISOString(); salvarJson(ESTADO, estado); log('Acesso do Instagram renovado por mais', Math.round(j.expires_in / 864e2) + ' dias'); }
    else log('Aviso: nao deu pra renovar o acesso agora:', JSON.stringify(j.error || j));
  } catch (e) { log('Aviso: falha ao renovar acesso:', e.message); }
}
async function publicar(urls, texto) {
  const eu = await contaInstagram();
  const id = eu.id;
  const filhos = [];
  for (const u of urls) filhos.push((await ig('POST', `/${id}/media`, { image_url: u, is_carousel_item: 'true' })).id);
  for (const f of filhos) await aguardar(f);
  const carrossel = (await ig('POST', `/${id}/media`, { media_type: 'CAROUSEL', children: filhos.join(','), caption: texto })).id;
  await aguardar(carrossel);
  await esperar(8000);
  const pub = await publicarQuandoPronto(id, carrossel);
  let link = '';
  try { link = (await ig('GET', `/${pub.id}`, { fields: 'permalink' })).permalink; } catch {}
  return { id: pub.id, link, usuario: eu.username };
}
// 13/12/2026: Jackson pediu o envio sincronizado no story. Depois do carrossel, a capa vai para o story em 9:16
// (fundo da propria capa desfocado e escurecido, capa no meio, chamada "novo post" embaixo).
async function storyDaCapa(buf, site = 'jacksonpires.com') {
  const { createCanvas, loadImage } = require('@napi-rs/canvas');
  const img = await loadImage(buf); const W = 1080, H = 1920;
  const c = createCanvas(W, H); const x = c.getContext('2d');
  const k = Math.max(W / img.width, H / img.height);
  x.filter = 'blur(40px) brightness(0.45)'; x.drawImage(img, (W - img.width * k) / 2, (H - img.height * k) / 2, img.width * k, img.height * k); x.filter = 'none';
  const w = 960, h = Math.round(img.height * w / img.width), y = Math.round((H - h) / 2) - 40;
  x.save(); x.shadowColor = 'rgba(0,0,0,0.6)'; x.shadowBlur = 40; x.drawImage(img, (W - w) / 2, y, w, h); x.restore();
  x.fillStyle = '#10b981'; x.font = '46px InterAGX'; x.textAlign = 'center';
  x.fillText('NOVO POST NO FEED', W / 2, y + h + 110);
  x.fillStyle = '#fff'; x.font = '34px InterAGX'; x.fillText('Toque no perfil e veja o preço no final', W / 2, y + h + 165);
  // 16/12: site no story (a API do Instagram nao deixa colocar figurinha de link, entao vai escrito)
  if (site) { x.fillStyle = '#ffffff'; x.fillRect(W / 2 - 360, y + h + 205, 720, 86); x.fillStyle = '#10b981'; x.font = '40px InterAGX'; x.fillText(site, W / 2, y + h + 262); }
  return c.encode('jpeg', 90);
}
async function publicarStory(url) {
  const eu = await contaInstagram();
  const c = (await ig('POST', `/${eu.id}/media`, { image_url: url, media_type: 'STORIES' })).id;
  await aguardar(c); await esperar(5000);
  return publicarQuandoPronto(eu.id, c);
}
async function publicarReel(video, texto) {
  const eu = await contaInstagram();
  const c = await ig('POST', `/${eu.id}/media`, { media_type: 'REELS', upload_type: 'resumable', caption: texto, share_to_feed: 'true' });
  const r = await fetch(`https://rupload.facebook.com/ig-api-upload/${cfg.instagram.versao || 'v26.0'}/${c.id}`, {
    method: 'POST', headers: { Authorization: `OAuth ${token()}`, offset: '0', file_size: String(video.length) }, body: video
  });
  const j = await r.json().catch(() => ({}));
  if (!r.ok || j.success === false) throw new Error('Falha ao enviar o vídeo: ' + JSON.stringify(j).slice(0, 300));
  log('Vídeo enviado, esperando o Instagram processar...');
  await aguardar(c.id, 60);
  await esperar(8000);
  const pub = await publicarQuandoPronto(eu.id, c.id);
  let link = '';
  try { link = (await ig('GET', `/${pub.id}`, { fields: 'permalink' })).permalink; } catch {}
  return { id: pub.id, link, usuario: eu.username };
}
// 11/12/2026: o post das 7h falhou com "A mídia não está pronta para ser publicada" (a Meta ainda processava o carrossel).
// Agora o publish tenta de novo por ate ~3 min antes de desistir.
async function publicarQuandoPronto(id, creation) {
  for (let t = 1; ; t++) {
    try { return await ig('POST', `/${id}/media_publish`, { creation_id: creation }); }
    catch (e) {
      if (t >= 12 || !/pronta|not ready|9007|2207027|aguarde/i.test(e.message)) throw e;
      log(`Mídia ainda não está pronta (tentativa ${t}), esperando 15 s...`); await esperar(15000);
    }
  }
}
async function aguardar(container, vezes = 30) {
  for (let t = 0; t < vezes; t++) {
    const s = await ig('GET', `/${container}`, { fields: 'status_code' });
    if (s.status_code === 'FINISHED') return;
    if (s.status_code === 'ERROR' || s.status_code === 'EXPIRED') throw new Error('Instagram recusou a mídia (' + s.status_code + ')');
    await esperar(vezes > 30 ? 6000 : 3000);
  }
  throw new Error('Instagram demorou demais pra processar');
}

// ---------------------------------------------------------------- principal
async function checar() {
  let ok = true;
  try { const eu = await contaInstagram(); log('Instagram OK, conta @' + (eu.username || eu.id), '(ID ' + eu.id + ')'); } catch (e) { ok = false; log('Instagram com problema:', e.message); }
  try { const r = await gh('GET', `/repos/${cfg.github.usuario}/${cfg.github.repositorio}`); log('GitHub OK, repositório', r.full_name, r.private ? '(PRIVADO, precisa ser público!)' : '(público)'); if (r.private) ok = false; } catch (e) { ok = false; log('GitHub com problema:', e.message); }
  try { const { total } = await buscar(cfg.faixas[0], 1); log('Site da AE OK,', total, 'imóveis na faixa 1'); } catch (e) { ok = false; log('Site da AE com problema:', e.message); }
  process.exit(ok ? 0 : 1);
}

// publica um post que ja foi montado (pelo --teste) e aprovado
async function publicarPronto() {
  let codigo = args[args.indexOf('--publicar') + 1];
  const ja = new Set(postados.map(p => p.codigo));
  if (!codigo || codigo.startsWith('--')) {
    const pastas = fs.readdirSync(POSTS).filter(d => fs.existsSync(path.join(POSTS, d, `${d}-legenda.txt`)) && !ja.has(d))
      .sort((a, b) => fs.statSync(path.join(POSTS, b)).mtimeMs - fs.statSync(path.join(POSTS, a)).mtimeMs);
    codigo = pastas[0];
  }
  if (!codigo) { log('Nenhum post montado esperando aprovação. Rode o testar.bat primeiro.'); return; }
  if (ja.has(codigo)) { log(`O imóvel ${codigo} já foi postado. Nada feito.`); return; }
  const pasta = path.join(POSTS, codigo);
  const nomes = fs.readdirSync(pasta).filter(f => /\.jpg$/i.test(f) && !/story/.test(f)).sort();
  const texto = fs.readFileSync(path.join(pasta, `${codigo}-legenda.txt`), 'utf8');
  const dados = lerJson(path.join(pasta, `${codigo}-dados.json`), {});
  if (dados.formato === 'reel') {
    const arq = path.join(VIDEOS, `${codigo}.mp4`);
    if (!fs.existsSync(arq)) throw new Error('Vídeo do Reels não encontrado: ' + arq);
    log(`Publicando o Reels do imóvel ${codigo}`);
    const res = await publicarReel(fs.readFileSync(arq), texto);
    postados.push({ codigo, formato: 'reel', data: new Date().toISOString(), preco: dados.preco, titulo: dados.titulo, post: res.id, link: res.link });
    salvarJson(POSTADOS, postados);
    log(`REELS POSTADO em @${res.usuario || cfg.instagram.usuario}: ${res.link || res.id}`);
    resumo(`## ✅ Reels postado\n${res.link || res.id}`);
    return;
  }
  log(`Publicando o post aprovado do imóvel ${codigo} (${nomes.length} imagens)`);
  await renovarToken();
  const urls = [];
  if (NUVEM) { for (const n of nomes) urls.push(linkPublico(codigo, n)); }
  else for (const n of nomes) { urls.push(await subirGithub(`posts/${codigo}/${n}`, fs.readFileSync(path.join(pasta, n)))); log('Subiu', n); }
  log('Imagens no ar no GitHub. Mandando pro Instagram...');
  await esperar(5000);
  const res = await publicar(urls, texto);
  postados.push({ codigo, ...(dados.luxo ? { luxo: true } : {}), ...(dados.prime ? { prime: true } : {}), data: new Date().toISOString(), preco: dados.preco, titulo: dados.titulo, post: res.id, link: res.link });
  salvarJson(POSTADOS, postados);
  log(`POSTADO em @${res.usuario || cfg.instagram.usuario}: ${res.link || res.id}`);
  // story sincronizado (13/12): se falhar, o post do feed ja saiu, entao so avisa. 26/12: desligado (so com COM_STORY=1)
  if (process.env.COM_STORY) try {
    // o story e montado junto com o post (fica no repositorio, entao o link publico ja existe)
    let nome = `${codigo}-story.jpeg`;
    if (!fs.existsSync(path.join(pasta, nome))) throw new Error('story não foi montado junto com o post');
    const st = fs.readFileSync(path.join(pasta, nome));
    const u = NUVEM ? linkPublico(codigo, nome) : await subirGithub(`posts/${codigo}/${nome}`, st);
    await esperar(5000); await publicarStory(u); log('Story publicado com a capa do post.');
  } catch (e) { log('Story não saiu (o post do feed saiu normal):', e.message); }
  resumo(`## ✅ Postado\n${res.link || res.id}`);
}

// 29/12/2026: NOVO FORMATO (pedido do Jackson). Todo imovel sai com fotos tratadas no Google Flow e legenda detalhada.
// Entrada: tratadas/<codigo>/ com 01.jpg, 02.jpg... (01 = capa), dados.json e legenda.txt. Monta posts/<codigo>/ e NAO posta.
async function montarTratado(codigo) {
  const origem = path.join(__dirname, 'tratadas', codigo);
  const im = lerJson(path.join(origem, 'dados.json'), null);
  if (!im) throw new Error('Falta tratadas/' + codigo + '/dados.json');
  if (!(im.preco > 0 && im.preco <= LUXO_MAX)) throw new Error('Preco fora da regra (ate R$ 600 mil): ' + im.preco);
  const texto = fs.readFileSync(path.join(origem, 'legenda.txt'), 'utf8').trim();
  if (!texto.includes(String(cfg.creci)) || !/tratamento de imagem/i.test(texto)) throw new Error('A legenda precisa do CRECI e do aviso de tratamento de imagem');
  if (!/O IMÓVEL/.test(texto) || !/VALORES/.test(texto)) throw new Error('Legenda incompleta: rode node agente02.js --legenda ' + codigo);
  if (texto.length > 2200) throw new Error('Legenda passou de 2200 caracteres: ' + texto.length);
  const arqs = fs.readdirSync(origem).filter(f => /^\d\d\.jpg$/.test(f)).sort();
  if (arqs.length < 4) throw new Error('Poucas fotos tratadas: ' + arqs.length);
  const bufs = arqs.slice(0, 9).map(f => fs.readFileSync(path.join(origem, f)));
  const cidade = cidadeCerta(im.cidade), total = bufs.length + 1;
  const ficha = [im.quartos ? plural(im.quartos, 'quarto', 'quartos') : '', im.area ? `${im.area} m²` : '', im.vagas ? plural(im.vagas, 'vaga', 'vagas') : ''].filter(Boolean).join(' · ');
  const imagens = [await capaLuxoV2({ ...im, modelo: 'preco', cidade, foto: bufs[0], total, etiqueta: `${im.tipo} · ${cidade}`, linha2: /condom/i.test(im.tipo) ? 'EM CONDOMÍNIO' : im.tipo.toUpperCase(), bairroCurto: im.bairro })];
  for (let i = 1; i < bufs.length; i++) imagens.push(await fotoLuxo({ foto: bufs[i], n: i, total, destaque: '', sub: '', limpa: true }));
  imagens.push(await fechoLuxo({ foto: bufs[0], total, preco: real(im.preco), ficha, local: im.condo ? `${im.condo} · ${im.bairro}` : `${im.bairro} · ${cidade}`, codigo: im.codigo, corretor: cfg.corretor, creci: cfg.creci }));
  const pasta = path.join(POSTS, codigo); fs.mkdirSync(pasta, { recursive: true });
  // 2 digitos: o publicar ordena por nome
  imagens.forEach((b, i) => fs.writeFileSync(path.join(pasta, `${codigo}-${String(i + 1).padStart(2, '0')}.jpg`), b));
  fs.writeFileSync(path.join(pasta, `${codigo}-legenda.txt`), texto);
  salvarJson(path.join(pasta, `${codigo}-dados.json`), { ...im, formato: 'post', luxo: true, tratado: true });
  log(`Post tratado montado em ${pasta} (${imagens.length} imagens). Nada foi postado.`);
}

// 30/12/2026: node agente02.js --legenda WD1234 WD5678 -> escreve tratadas/<codigo>/dados.json e legenda.txt com TODAS as informacoes do site. NAO posta.
// Se ja existir legenda.txt, a primeira linha (gancho) e mantida.
async function escreverLegendas(cods) {
  let w = JSON.parse(await pegar('https://www.jacksonpires.com/wd.json')); if (!Array.isArray(w)) w = Object.values(w)[0];
  for (const cod of cods) {
    const x = w.find(i => String(i.c) === cod); if (!x) { log(`${cod}: nao esta mais no site (pode ter sido vendido). Nada mudou.`); continue; }
    const im = await enriquecer({ codigo: cod, titulo: `${x.t} ${x.br || ''}`.trim(), tipo: x.t, preco: x.v, bairro: x.br || '', cidade: x.ci || 'Sorocaba', condo: (x.e || '').replace(/^Condom[ií]nio:\s*/i, '').trim(), area: x.a > 0 && x.a <= 2000 ? x.a : 0, quartos: x.d || 0, suites: x.s || 0, vagas: x.g || 0, banheiros: x.b || 0, condominio: 0, descricao: '' }, pegar);
    const dir = path.join(__dirname, 'tratadas', cod), arq = path.join(dir, 'legenda.txt'); fs.mkdirSync(dir, { recursive: true });
    const velha = fs.existsSync(arq) ? fs.readFileSync(arq, 'utf8').split('\n')[0].trim() : '';
    const antigo = lerJson(path.join(dir, 'dados.json'), {}) || {}; if (antigo.bairro) im.bairro = antigo.bairro; // grafia ja revisada
    if (antigo.condo) im.condo = antigo.condo;
    if (antigo.extras) im.extras = antigo.extras; // itens conferidos nas fotos
    const texto = legendaTudo(im, { tratada: true, ...(velha ? { gancho: velha } : {}) });
    fs.writeFileSync(arq, texto); salvarJson(path.join(dir, 'dados.json'), { ...im, descricao: undefined });
    log(`${cod}: legenda completa com ${texto.length} caracteres`);
  }
}

async function mainLuxo() {
  // 29/12/2026: trava. Foto original nao vai mais para o Instagram (SEM_TRATAMENTO=1 volta ao formato antigo).
  if (!process.env.SEM_TRATAMENTO) { log('[LUXO] Formato antigo desligado: so posta imovel com foto tratada no Flow (fila-tratada.txt).'); return; }
  // 3 por dia (8h, 12h e 18h, pedido de 15/12): se ja sairam 3 hoje (horario de Brasilia), nao posta outro
  const hojeBR = new Date(Date.now() - 3 * 3600e3).toISOString().slice(0, 10);
  const PRIME = !!process.env.LUXO_PRIME;
  if (PRIME && postados.filter(p => p.prime && new Date(new Date(p.data).getTime() - 3 * 3600e3).toISOString().slice(0, 10) === hojeBR).length >= 3) { log('[PRIME] Ja sairam os 3 posts prime de hoje. Nada a fazer.'); return; }
  if (!PRIME && !process.env.AMOSTRA && postados.filter(p => p.luxo && !p.prime && new Date(new Date(p.data).getTime() - 3 * 3600e3).toISOString().slice(0, 10) === hojeBR).length >= 3) { log('[LUXO] Ja sairam os 3 posts de hoje. Nada a fazer.'); return; }
  log(`[LUXO] Procurando a casa mais bonita de até ${real(LUXO_MAX)} (de preferência em condomínio)${TESTE ? ' (TESTE, sem postar)' : ''}`);
  const montados = fs.readdirSync(POSTS).filter(d => fs.statSync(path.join(POSTS, d)).isDirectory());
  const ja = new Set([...postados.map(p => p.codigo), ...(NUVEM ? montados : [])]);
  const candidatos = [];
  // 14/12/2026: Jackson pediu "esqueça os produtos da AE, agora do meu site". Fonte = jacksonpires.com/mundo.json
  // (casas em condominio da imobiliaria parceira que aparecem no site dele). O site guarda ate 5 fotos por imovel.
  const SITE = process.env.LUXO_FONTE !== 'ae';
  if (SITE) {
    // 23/12/2026: Jackson pediu "veja da wd agora". Fonte padrao = jacksonpires.com/wd.json (fotos completas no robustcrm;
    // o vistahost da MH passou a responder HTTP 418 e derrubou os posts de 23/12). LUXO_FONTE=mh volta para a MH.
    const WD = process.env.LUXO_FONTE !== 'mh';
    const MH = WD ? '' : 'https://cdn.vistahost.com.br/mundohou/vista.imobi/fotos/';
    let lista = []; try { lista = JSON.parse(await pegar(WD ? 'https://www.jacksonpires.com/wd.json' : 'https://www.jacksonpires.com/mundo.json')); } catch (e) { log('Falha ao ler o site:', e.message); }
    log(`Site (${WD ? 'WD' : 'MH'}): ${lista.length} imoveis lidos`);
    for (const x of lista) {
      const codigo = WD ? String(x.c) : 'MH' + x.c;
      // 26/12/2026: Jackson pediu "tudo do meu site", todo imovel de ate R$ 600 mil, 1 post por hora das 7h as 19h
      // PRIME (26/12): imovel acima de R$ 1 milhao, 3 vezes ao dia, com a linha dourada
      if (!x.t || !(PRIME ? x.v >= 1000000 && /^(Casa|Sobrado|Apartamento|Casa em Condomínio|Sobrado em Condomínio)$/.test(x.t) && x.f && x.f.length >= 8 : x.v >= LUXO_MIN && x.v <= LUXO_MAX) || !x.f || x.f.length < 5 || ja.has(codigo)) continue;
      const im = { codigo, titulo: `${x.t}${x.d ? ' ' + x.d + ' quartos' : ''} ${x.br}`, tipo: x.t, preco: x.v, bairro: x.br || '', cidade: x.ci || 'Sorocaba',
        condo: (x.e || '').replace(/^Condom[ií]nio:\s*/i, '').trim(), area: (x.a > 0 && x.a <= (/terreno|ch[aá]cara|fazenda|s[ií]tio|galp/i.test(x.t) ? 5000000 : 2000)) ? x.a : 0 /* 26/12: area absurda no cadastro (ex.: casa com 443000 m2) fica de fora */, quartos: x.d || 0, suites: x.s || 0, vagas: x.g || 0, condominio: 0, descricao: '',
        fotos: x.f.slice(0, 49).map(f => MH + f) /* 26/12: todas as fotos (ate 49: capa + 8 slides de ate 6 fotos) */, doCondo: /condom/i.test(x.t), data: x.dt };
      im.nota = notaBeleza(im); candidatos.push(im);
    }
    // vitrine: grade com a 1a e a 2a foto de cada candidata, para o Claude escolher a mais bonita olhando
    try {
      const { createCanvas, loadImage } = require('@napi-rs/canvas');
      const cs = candidatos.slice(0, 40), cw = 300, ch = 200, cols = 4;
      const cv = createCanvas(cols * cw * 2, Math.ceil(cs.length / cols) * (ch + 30)); const cx = cv.getContext('2d');
      cx.fillStyle = '#fff'; cx.fillRect(0, 0, cv.width, cv.height); cx.font = 'bold 22px sans-serif';
      for (let i = 0; i < cs.length; i++) {
        const X = (i % cols) * cw * 2, Y = Math.floor(i / cols) * (ch + 30);
        for (let k = 0; k < 2; k++) { try { const im = await loadImage(await pegar(cs[i].fotos[k], 'buffer')); cx.drawImage(im, X + k * cw, Y + 30, cw - 4, ch); } catch {} }
        cx.fillStyle = '#000'; cx.fillText(`${cs[i].codigo} ${real(cs[i].preco)} ${cs[i].bairro}`.slice(0, 48), X + 4, Y + 24);
      }
      fs.writeFileSync(path.join(__dirname, 'aprovacao', 'vitrine.jpg'), await cv.encode('jpeg', 80));
    } catch (e) { log('Vitrine falhou:', e.message); }
    // se o Claude/Jackson escolheu um codigo em aprovacao/escolha.txt, ele vai na frente
    try { const esc = fs.readFileSync(path.join(__dirname, 'aprovacao', 'escolha.txt'), 'utf8').trim().split(/\s+/).filter(Boolean);
      if (esc.length) { const ok = candidatos.filter(c => esc.includes(c.codigo)); if (ok.length) { candidatos.length = 0; candidatos.push(...ok.sort((a, b) => esc.indexOf(a.codigo) - esc.indexOf(b.codigo))); } } } catch {}
  }
  // 11/12: o filtro de tipo da AE nao funciona (a busca de condominio volta 1946 imoveis de todos os tipos).
  // Entao le ate 6 paginas e marca "em condominio" pelo proprio anuncio (tipo, taxa de condominio ou nome do condominio).
  const emCondominio = im => /condom/i.test(im.tipo) || im.condominio > 0 || !!(im.condo && im.condo.toLowerCase() !== (im.bairro || '').toLowerCase());
  const nCondo = () => candidatos.filter(c => c.doCondo).length;
  // 13/12: 12 paginas so davam 1 casa nova; agora le ate 45
  for (let pagina = 1; !SITE && pagina <= 45 && nCondo() < 6; pagina++) {
    let r; try { r = await buscarLuxo(pagina, 'casa-em-condominio'); } catch (e) { log('Falha na busca', e.message); break; }
    // 13/12: a AE as vezes devolve a pagina vazia (2 rodadas seguidas acharam 0). Tenta de novo ate 3x antes de desistir.
    for (let t = 1; t <= 3 && !r.lista.length; t++) { log(`Busca voltou vazia (pagina ${pagina}), tentando de novo (${t}/3)`); await esperar(20000); try { r = await buscarLuxo(pagina, 'casa-em-condominio'); } catch {} }
    if (pagina === 1) log(`Encontrados ${r.total} na busca`);
    if (!r.lista.length) break;
    for (const item of r.lista) {
      if (ja.has(item.codigo) || candidatos.some(c => c.codigo === item.codigo)) continue;
      try {
        const im = await lerImovel(item);
        if (!(im.preco >= LUXO_MIN && im.preco <= LUXO_MAX) || !/^(casa|sobrado)/i.test(im.tipo.trim()) /* so casas (pedido do Jackson 06/12): nada de apartamento, terreno ou sala */ || im.fotos.length < 12 /* 13/12: 10 fotos sem repetir pede anuncio com bastante foto */ || !im.bairro || (im.area && im.area < 70)) continue;
        // 11/12: SO casa em condominio, nada que pareca apartamento (casa sobreposta, bloco, andar, elevador)
        if (!emCondominio(im) || /apartamento|sobrepost|\bbloco\b|\bandar\b|elevador|torre/i.test(`${im.titulo} ${im.descricao || ''}`)) continue;
        im.nota = notaBeleza(im); im.doCondo = true; candidatos.push(im);
      } catch (e) { log('Pulei', item.codigo, e.message); }
    }
  }
  log(`Candidatas: ${candidatos.length} (${nCondo()} em condominio)`);
  if (!candidatos.length) { log('Nenhuma casa nova de até R$ 700 mil. Nada postado.'); return; }
  // 11/12: condominio SEMPRE na frente (pedido do Jackson); casa comum so se nenhuma de condominio tiver foto de fachada
  let escLista = []; try { escLista = fs.readFileSync(path.join(__dirname, 'aprovacao', 'escolha.txt'), 'utf8').split(/\s+/).filter(Boolean); } catch {}
  if (!SITE) candidatos.sort((a, b) => (b.doCondo - a.doCondo) || (b.nota - a.nota));
  // 26/12: sem casa escolhida a olho, mistura os tipos: as mais bonitas na frente, com sorteio para variar
  else if (!candidatos.some(c => escLista.includes(c.codigo))) { for (const c of candidatos) c._o = c.nota + Math.random() * 4; candidatos.sort((a, b) => b._o - a._o); }
  const cache = new Map();
  const baixar = async u => { if (!cache.has(u)) cache.set(u, await pegar(u, 'buffer')); return cache.get(u); };
  // a primeira foto TEM que ser a casa por fora: pula quem nao tem foto de fachada
  let im = null, ordem = null;
  for (const c of candidatos.slice(0, 14)) {
    // 15/12: casa escolhida a olho na vitrine (escolha.txt) ja tem a fachada como 1a foto; o detector recusava casas boas
    let escolhidas = []; try { escolhidas = fs.readFileSync(path.join(__dirname, 'aprovacao', 'escolha.txt'), 'utf8').split(/\s+/); } catch {}
    // 26/12: fachada na frente so vale para casa e sobrado; apartamento, terreno e os outros saem na ordem do anuncio
    const o = escolhidas.includes(c.codigo) ? c.fotos : /^(casa|sobrado)/i.test(c.tipo) ? await (async () => { const r = await fachadaOuNada(c.fotos.slice(0, 12), baixar); return r ? [...r, ...c.fotos.filter(f => !r.includes(f))] : null; })() : c.fotos;
    if (o) { im = c; ordem = o; break; }
    log(`Pulei ${c.codigo} (${c.doCondo ? 'condominio' : 'casa comum'}, nota ${c.nota}): nenhuma foto da casa por fora`);
  }
  if (!im) { im = candidatos[0]; ordem = im.fotos; log(`Nenhuma das 14 primeiras tinha fachada clara: sai ${im.codigo} na ordem do anuncio (o horario nao fica vazio).`); }
  log(`Escolhida ${im.codigo} (nota ${im.nota}): ${im.titulo} | ${real(im.preco)} | ${im.fotos.length} fotos`);

  if (SITE) { im = await enriquecer(im, pegar); log(`Detalhes: ${im.quartos} quartos, ${im.suites} suites, ${im.banheiros} banheiros, ${im.vagas} vagas, ${im.area} m2`); }
  const pasta = path.join(POSTS, im.codigo); fs.mkdirSync(pasta, { recursive: true });
  const temPiscina = /piscina/i.test(im.descricao || '');
  // 26/12 (14h59): Jackson fechou em 10 fotos por imovel, uma por slide (fachada + as 9 mais bonitas), como ja era.
  // A grade com varias fotos por slide (gradeLuxo) fica guardada, sem uso.
  const esc = await escolherFotosLuxo(ordem, baixar, temPiscina, 9);
  const sel = esc.fotos;
  const bufs = []; for (const u of sel) bufs.push(await baixar(u));
  const grupos = bufs.slice(1).map(f => [f]);
  const emCondo = /condom/i.test(im.tipo) || im.condominio > 0;
  const cidade = cidadeCerta(im.cidade);
  const dest = destaquesLuxo(im);
  const condoOk = im.condo && im.condo.toLowerCase() !== im.bairro.toLowerCase();
  const ficha = [im.suites ? plural(im.suites, 'suíte', 'suítes') : im.quartos ? plural(im.quartos, 'quarto', 'quartos') : '', im.area ? `${im.area} m²` : '', im.vagas ? plural(im.vagas, 'vaga', 'vagas') : ''].filter(Boolean).join(' · ');
  const total = grupos.length + 2; // capa + miolo + o slide do preço
  const ds = esc.piscina ? dest : dest.filter(x => x.destaque !== 'Piscina');
  const dPisc = ds.find(x => x.destaque === 'Piscina'); // 11/12: fotos sem texto (texto generico em cima de quarto confundia). So a piscina ganha o destaque na foto dela.
  // 17/12: Jackson escolheu a capa com o preco na cara (modelo 'preco')
  const fichaP = [im.suites ? plural(im.suites, 'suíte', 'suítes') : im.quartos ? plural(im.quartos, 'quarto', 'quartos') : '', im.area ? `${Math.round(im.area)} m²` : '', im.vagas ? plural(im.vagas, 'vaga', 'vagas') : ''].filter(Boolean).join(' · ');
  const dPrime = { tipo: im.tipo, condo: condoOk ? im.condo : '', bairro: im.bairro, cidade, precoTxt: real(im.preco), ficha: fichaP, codigo: im.codigo, corretor: cfg.corretor, creci: cfg.creci, local: `${condoOk ? im.condo : im.bairro} · ${cidade}` };
  const imagens = [PRIME ? await capaPrime({ ...dPrime, foto: bufs[0] }) : await capaLuxoV2({ ...im, modelo: 'preco', cidade, foto: bufs[0], total, etiqueta: `${im.tipo} · ${cidade}`, linha2: /condom/i.test(im.tipo) ? 'EM CONDOMÍNIO' : im.tipo.toUpperCase(), bairroCurto: im.bairro })];
  for (let i = 0; i < grupos.length; i++) {
    if (grupos[i].length === 1 && !PRIME) imagens.push(await fotoLuxo({ foto: grupos[i][0], n: i + 1, total, destaque: '', sub: '' }));
    else if (grupos[i].length === 1) imagens.push(await fotoPrime({ foto: grupos[i][0], n: i + 1, total }));
    else imagens.push(await gradeLuxo({ fotos: grupos[i], n: i + 1, total, prime: PRIME }));
  }
  imagens.push(PRIME ? await fechoPrime({ ...dPrime, foto: bufs[0] }) : await fechoLuxo({ foto: bufs[0], total, preco: real(im.preco), ficha, local: condoOk ? `${im.condo} · ${im.bairro}` : `${im.bairro} · ${cidade}`, codigo: im.codigo, corretor: cfg.corretor, creci: cfg.creci }));
  const nomes = imagens.map((_, i) => `${im.codigo}-${i + 1}${i === 0 ? '-capa' : ''}.jpg`);
  imagens.forEach((b, i) => fs.writeFileSync(path.join(pasta, nomes[i]), b));
  const texto = legendaTudo(im);
  fs.writeFileSync(path.join(pasta, `${im.codigo}-legenda.txt`), texto);
  salvarJson(path.join(pasta, `${im.codigo}-dados.json`), { ...im, descricao: undefined, formato: 'post', luxo: true, ...(PRIME ? { prime: true } : {}), fotosUsadas: sel });
  // 26/12/2026: Jackson pediu "nao iremos mais subir nada nos stories". COM_STORY=1 volta a montar e publicar o story.
  if (process.env.COM_STORY) try { fs.writeFileSync(path.join(pasta, `${im.codigo}-story.jpeg`), await storyDaCapa(imagens[0], 'jacksonpires.com')); } catch (e) { log('Não consegui montar o story:', e.message); }
  log('Post de luxo montado em', pasta);
  saida('codigo', im.codigo); saida('formato', 'post');
  resumo([`## 💎 Post de luxo: ${im.titulo}`, `**${real(im.preco)}** · código ${im.codigo} · nota ${im.nota} · [ver no site da AE](${im.url})`, '',
    nomes.map(nm => `<img src="${linkPublico(im.codigo, nm)}" width="200">`).join(' '), '', '### Legenda', '```', texto, '```'].join('\n'));
  if (TESTE) { log(`Post de luxo ${im.codigo} MONTADO. Nada foi postado.`); return; }
  const urls = [];
  for (let i = 0; i < imagens.length; i++) urls.push(await subirGithub(`posts/${im.codigo}/${nomes[i]}`, imagens[i]));
  await esperar(5000);
  const res = await publicar(urls, texto);
  postados.push({ codigo: im.codigo, luxo: true, data: new Date().toISOString(), preco: im.preco, titulo: im.titulo, post: res.id, link: res.link });
  salvarJson(POSTADOS, postados);
  log(`POSTADO em @${res.usuario}: ${res.link || res.id}`);
}

async function main() {
  if (CHECAR) return checar();
  if (args.includes('--publicar')) return publicarPronto();
  if (args.includes('--tratado')) return montarTratado(args[args.indexOf('--tratado') + 1]);
  if (cfg.pedirAprovacao) TESTE = true; // monta e espera o ok do Jackson
  if (LUXO) return mainLuxo();
  const agora = new Date(new Date().toLocaleString('en-US', { timeZone: 'America/Sao_Paulo' }));
  const hora = agora.getHours();
  if (!NUVEM && !TESTE_MANUAL && !faixaArg && (hora < cfg.horaInicio || hora > cfg.horaFim)) { log(`Fora do horário (${hora}h), nada a fazer.`); return; }
  const montados = fs.readdirSync(POSTS).filter(d => fs.statSync(path.join(POSTS, d)).isDirectory());
  const n = faixaArg || (NUVEM ? (montados.length % cfg.faixas.length) + 1
    : ((hora - cfg.horaInicio) % cfg.faixas.length + cfg.faixas.length) % cfg.faixas.length + 1);
  const faixa = cfg.faixas[n - 1];
  const ciclo = cfg.ciclo || { reels: 4, posts: 3 };
  const formato = formatoArg || ((montados.length % (ciclo.reels + ciclo.posts)) < ciclo.reels ? 'reel' : 'post');
  log(`[${formato.toUpperCase()}] Rodando faixa ${n}: ${faixa.quartos} quarto(s), ${real(faixa.min)} a ${real(faixa.max)}${TESTE ? ' (TESTE, sem postar)' : ''}`);

  const ja = new Set([...postados.map(p => p.codigo), ...(NUVEM ? montados : [])]);
  // Trava contra o mesmo imovel cadastrado com outro codigo (11/11: Piazza di Roma saiu 2x):
  // mesmo bairro, mesmos quartos, area e preco com ate 5% de diferenca = parecido demais.
  const jaDados = [...ja].map(c => lerJson(path.join(POSTS, c, `${c}-dados.json`), null)).filter(Boolean);
  const perto = (a, b) => a && b && Math.abs(a - b) / Math.max(a, b) <= 0.05;
  const parecido = im => jaDados.find(d => d.bairro && d.bairro.toLowerCase() === (im.bairro || '').toLowerCase()
    && d.quartos === im.quartos && perto(d.area, im.area) && perto(d.preco, im.preco));
  let escolhido = null;
  for (let pagina = 1; pagina <= (cfg.paginasMax || 15) && !escolhido; pagina++) {
    const { lista, total } = await buscar(faixa, pagina);
    if (pagina === 1) log(`Encontrados ${total} imóveis nessa faixa`);
    if (!lista.length) break;
    for (const item of lista) {
      if (ja.has(item.codigo)) continue;
      try {
        const im = await lerImovel(item);
        const motivo = !(im.preco >= faixa.min && im.preco <= faixa.max) ? 'preço fora da faixa'
          : im.quartos !== faixa.quartos ? 'quartos diferentes' : im.fotos.length < 4 ? 'poucas fotos' : !im.bairro ? 'sem bairro' : '';
        if (motivo) { ja.add(item.codigo); continue; }
        const igual = parecido(im);
        if (igual) { log(`Pulei ${im.codigo}: parecido demais com o ${igual.codigo} ja postado`); ja.add(item.codigo); continue; }
        escolhido = im; break;
      } catch (e) { log('Pulei', item.codigo, e.message); }
    }
  }
  if (!escolhido) { log('Nenhum imóvel novo nessa faixa. Nada postado.'); return; }
  const im = escolhido;
  log(`Escolhido ${im.codigo}: ${im.titulo} | ${real(im.preco)} | ${im.fotos.length} fotos`);

  const pasta = path.join(POSTS, im.codigo); fs.mkdirSync(pasta, { recursive: true });
  // a foto da entrada/fachada sempre vai primeiro (capa)
  const cache = new Map();
  const baixar = async u => { if (!cache.has(u)) cache.set(u, await pegar(u, 'buffer')); return cache.get(u); };
  const ordem = await fachadaPrimeiro(im.fotos, baixar);
  if (ordem[0] !== im.fotos[0]) log('Fachada encontrada na foto', im.fotos.indexOf(ordem[0]) + 1, 'e colocada como capa');
  const sel = escolherFotos(ordem);
  const bufs = [];
  for (const u of sel) bufs.push(await baixar(u));
  if (formato === 'reel') {
    fs.mkdirSync(VIDEOS, { recursive: true });
    const tmp = fs.mkdtempSync(path.join(require('os').tmpdir(), 'reel-'));
    const quadros = [];
    for (const [i, b] of bufs.entries()) { const q = path.join(tmp, `q${i}.jpg`); fs.writeFileSync(q, await quadroVertical(b, { seta: i === 0 })); quadros.push(q); }
    const arq = path.join(VIDEOS, `${im.codigo}.mp4`);
    montarReel(quadros, arq, path.join(DIR, 'trilha.mp3'), cfg.duracaoReel || 10);
    fs.copyFileSync(quadros[0], path.join(pasta, `${im.codigo}-reel-capa.jpg`));
    const texto = legendaTudo(im);
    fs.writeFileSync(path.join(pasta, `${im.codigo}-legenda.txt`), texto);
    salvarJson(path.join(pasta, `${im.codigo}-dados.json`), { ...im, descricao: undefined, formato: 'reel', fotosUsadas: sel });
    log('Reels montado em', arq);
    saida('codigo', im.codigo); saida('formato', 'reel');
    resumo([`## 🎬 Reels: ${im.titulo}`, `**${real(im.preco)}** · código ${im.codigo} · [ver no site da AE](${im.url})`, '',
      '### Legenda', '```', texto, '```'].join('\n'));
    if (TESTE) { log(`Reels do imóvel ${im.codigo} MONTADO. Nada foi postado.`); return; }
    const res = await publicarReel(fs.readFileSync(arq), texto);
    postados.push({ codigo: im.codigo, formato: 'reel', data: new Date().toISOString(), faixa: n, preco: im.preco, titulo: im.titulo, post: res.id, link: res.link });
    salvarJson(POSTADOS, postados);
    log(`REELS POSTADO em @${res.usuario}: ${res.link || res.id}`);
    return;
  }
  const imagens = [(cfg.estiloCapa || 'seta') === 'seta' ? await capaSeta({ foto: bufs[0] }) : await capa({
    foto: bufs[0], categoria: `${im.tipo} · ${plural(im.quartos, 'quarto', 'quartos')}`,
    nome: im.condo || im.bairro, bairro: im.condo ? im.bairro : `${im.cidade} · SP`, cidade: im.condo ? `${im.cidade} · SP` : '',
    stats: [
      { v: im.area ? `${im.area} m²` : '-', l: /priv/.test(im.areaTipo) ? 'Área privativa' : /terreno/.test(im.areaTipo) ? 'Terreno' : 'Área total' },
      { v: `${im.quartos}`, l: im.suites ? `Dorm. · ${plural(im.suites, 'suíte', 'suítes')}` : (im.quartos === 1 ? 'Dormitório' : 'Dormitórios') },
      { v: im.vagas || '-', l: im.vagas === 1 ? 'Vaga' : 'Vagas' }
    ],
    preco: real(im.preco), precoObs: im.condominio > 0 ? `Condomínio ${real(im.condominio)}` : '',
    corretor: cfg.corretor, creci: cfg.creci
  })];
  for (const b of bufs.slice(1)) imagens.push(await foto(b));
  const nomes = imagens.map((_, i) => `${im.codigo}-${i + 1}${i === 0 ? '-capa' : ''}.jpg`);
  imagens.forEach((b, i) => fs.writeFileSync(path.join(pasta, nomes[i]), b));
  const texto = legendaTudo(im);
  fs.writeFileSync(path.join(pasta, `${im.codigo}-legenda.txt`), texto);
  salvarJson(path.join(pasta, `${im.codigo}-dados.json`), { ...im, descricao: undefined, formato: 'post', fotosUsadas: sel });
  log('Imagens e legenda salvas em', pasta);

  saida('codigo', im.codigo); saida('formato', 'post');
  resumo([`## 🏠 ${im.titulo}`, `**${real(im.preco)}** · código ${im.codigo} · [ver no site da AE](${im.url})`, '',
    nomes.map(nm => `<img src="${linkPublico(im.codigo, nm)}" width="220">`).join(' '), '',
    '### Legenda', '```', texto, '```', '', 'Pra postar, aprove o job **publicar**. Pra descartar, rejeite.'].join('\n'));
  if (TESTE) { log(`Post do imóvel ${im.codigo} MONTADO e esperando aprovação. Nada foi postado. Pra publicar: publicar.bat`); return; }

  await renovarToken();
  const urls = [];
  for (let i = 0; i < imagens.length; i++) urls.push(await subirGithub(`posts/${im.codigo}/${nomes[i]}`, imagens[i]));
  log('Imagens no ar no GitHub');
  await esperar(5000);
  const res = await publicar(urls, texto);
  postados.push({ codigo: im.codigo, data: new Date().toISOString(), faixa: n, preco: im.preco, titulo: im.titulo, post: res.id, link: res.link });
  salvarJson(POSTADOS, postados);
  log(`POSTADO em @${res.usuario}: ${res.link || res.id}`);
}

(args.includes('--legenda') ? escreverLegendas(args.filter(x => /^(WD)?\d+$/.test(x))) : main()).catch(e => { log('ERRO:', e.message + (e.cause ? ' | ' + (e.cause.code || e.cause.message) : '')); process.exit(1); });
