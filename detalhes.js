// 30/12/2026: Jackson pediu "coloque em todas as legendas todas as informacoes".
// O site dele guarda a descricao e os dados completos em /desc/NN.json e /info/NN.json (NN = 2 ultimos digitos do codigo).
// enriquecer(im, pegar): completa quartos, suites, banheiros, vagas, area, terreno, condominio, IPTU, caracteristicas e descricao.
// legendaCompleta(im, o): monta a legenda. So entra dado que veio do anuncio; numero absurdo do cadastro fica de fora.
const LIMITE = 2150; // o Instagram aceita 2200
const sa = s => String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().trim();
const real = v => 'R$ ' + (Math.round(v * 100) % 100 ? v.toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) : Math.round(v).toLocaleString('pt-BR'));
const m2 = v => `${(Math.round(v * 100) / 100).toLocaleString('pt-BR')} m²`;
const pl = (n, s, p) => `${n} ${n === 1 ? s : p}`;
const EXT = { um: 1, uma: 1, dois: 2, duas: 2, tres: 3, quatro: 4, cinco: 5 };
const num = t => EXT[t] || parseInt(t, 10) || 0;
const N = '(\\d{1,2}|um|uma|dois|duas|tres|quatro|cinco)';
function contar(d, re) { const m = sa(d).match(new RegExp(`(?:^|[^\\d,.])${N}\\s*(?:amplos? |amplas? |bons |belos )?(?:${re})`)); const n = m ? num(m[1]) : 0; return n > 0 && n <= 20 ? n : 0; }

const FORA = /oferece uma excelente oportunidade|confira (os detalhes|abaixo|tudo)|^ref\b|c[oó]digo|creci|whats|telefone|ligue|fale (com|conosco)|entre em contato|agende|^\W*(valor|pre[cç]o|venda|condom[ií]nio|iptu)\s*(de venda)?\s*:?\s*[\d.,]+|r\$|https?:|www\.|@|\(?\d{2}\)?\s?9?\d{4}[- ]?\d{4}|\b(rua|avenida|av\.|alameda|travessa)\s+[A-ZÀ-Ú]|pr[oó]ximo investimento|garantid|imperd[ií]vel|informar\)|imobili[aá]ria|imagine|n[aã]o perca|venha (conhecer|viver)|descubra|encant|dos (seus )?sonhos|seu sonho|sempre sonhou|seu novo lar|aproveite|valoriza|rentab|alta procura|potencial de|para invest|investimento/i;
const ACENTOS = [['dormitorio', 'dormitório'], ['suite', 'suíte'], ['armario', 'armário'], ['\\barea', 'área'], ['servico', 'serviço'], ['banheiro social', 'banheiro social'], ['condominio', 'condomínio'], ['salao', 'salão'], ['proximo', 'próximo'], ['agua', 'água'], ['ceramico', 'cerâmico'], ['\\blavado\\b', 'lavabo']];
function arrumar(l) {
  l = l.replace(/[\p{Extended_Pictographic}\uFE0F\u200D]/gu, '').replace(/^[\s\-–—•*·✓✔.:]+/, '').replace(/[\s;:.,!-]+$/, '').replace(/\s*[—–]\s*/g, ', ').replace(/\s+([,.])/g, '$1').replace(/\s{2,}/g, ' ').replace(/^\((.*)\)$/, '$1').trim();
  for (const [a, b] of ACENTOS) l = l.replace(new RegExp(a, 'gi'), x => x[0] === x[0].toUpperCase() ? b[0].toUpperCase() + b.slice(1) : b);
  if (l && l === l.toUpperCase()) l = l.toLowerCase();
  if (l.length <= 45 && /^(sala|cozinha|[aá]rea|quintal|varanda|sacada|piso|port[aã]o|armário|suíte|banheiro|quarto|lavabo|churrasqueira|piscina|garagem|jardim|espa[cç]o|\d)/i.test(l)) l = l.toLowerCase();
  l = l.replace(/^([2-9]|\d{2}) (vaga|quarto|banheiro|suíte)\b/i, '$1 $2s');
  return l.replace(/^./, c => c.toUpperCase());
}
// linha que so repete quartos, suites, banheiros, vagas ou area (ja vao na ficha)
const COMODO = `${N}\\s*(amplos?|amplas?)?\\s*(quartos?|dormitorios?|suites?|banheiros?|vagas?|garagem|garagens)(\\s*(amplos?|sociais|social|de garagem|para carros?|no total))*`;
const REPETE = new RegExp(`^${COMODO}((\\s*[,;/(-]+\\s*|\\s+)(sendo |com |e )?${COMODO}\\)?)*$`);
const AREA = /^(area (construida|util|privativa|total|do terreno|construida total)?:?\s*)?(de\s*)?[\d.,]+\s*m[²2](\s*(de\s*)?(area)?\s*(construida|util|privativa|total|de terreno)?)?$/;

const PERTO = /^(banco|escola|creche|faculdade|universidade|farmacia|hospital|igreja|padaria|posto de combustivel|supermercado|mercado|shopping|transporte publico|ubs|upa|veterinario|restaurante|parque|ponto de onibus|rodovia|centro comercial|comercio|lanchonete|acougue|pet ?shop|clinica|correios|loterica|terminal|avenida)/;
const NOMES = { '24 horas': 'Portaria 24 horas', 'infra ar condicionado': 'Infraestrutura para ar-condicionado', 'ar condicionado previsao': 'Previsão para ar-condicionado', 'ar condicionado instalado': 'Ar-condicionado instalado', 'medidor de agua individual': 'Medidor de água individual' };

function lerDescricao(texto) {
  const itens = [], frases = [];
  for (const bruta of String(texto || '').replace(/[\u2060\u200B-\u200D\uFEFF]/g, '').replace(/\r/g, '').replace(/\\n/g, '\n').replace(/\s[*•]\s/g, '\n').split('\n')) {
    if (!bruta.trim() || /^[^:]{3,40}:\s*$/.test(bruta.trim()) || /^\W*(destaques|caracter[ií]sticas|detalhes|diferenciais|sobre|descri[cç][aã]o)\b.{0,20}$/i.test(bruta.trim())) continue;
    const partes = bruta.length > 110 ? bruta.split(/(?<=[.!?])\s+/) : [bruta];
    for (const p of partes) {
      if (FORA.test(p)) continue;
      const l = arrumar(p), s = sa(l);
      if (s.length < 4 || REPETE.test(s) || AREA.test(s)) continue;
      if (/^(banheiros?|quartos?|dormitorios?|garagem|vagas?)$/.test(s)) continue;
      if (/^(casa|apartamento|sobrado|imovel|terreno|chacara|kitnet|apto)\b.*\b(a venda|em sorocaba|sorocaba\/sp)/.test(s)) continue; // titulo repetido
      const alvo = l.length <= 90 && partes.length === 1 ? itens : frases;
      if (![...itens, ...frases].some(x => sa(x) === s)) alvo.push(l);
    }
  }
  return { itens, frases };
}

// itens citados no meio de frase de propaganda (que nao entra na legenda). Ignora "possibilidade de piscina", "perto de academia" etc.
const CHAVES = [['piscina', 'Piscina'], ['churrasqueira', 'Churrasqueira'], ['espaco gourmet|area gourmet|varanda gourmet', 'Espaço gourmet'], ['salao de festas', 'Salão de festas'], ['salao de jogos', 'Salão de jogos'], ['playground', 'Playground'], ['academia', 'Academia'], ['quadra', 'Quadra'], ['brinquedoteca', 'Brinquedoteca'], ['portaria (e seguranca )?24', 'Portaria 24 horas'], ['elevador', 'Elevador'], ['varanda|sacada', 'Varanda'], ['armarios planejados|moveis planejados', 'Armários planejados'], ['closet', 'Closet'], ['aceita financiamento|pode ser financiad', 'Aceita financiamento'], ['permuta', 'Estuda permuta']];
function palavras(d) {
  const fr = sa(d).split(/\n|(?<=[.!?])\s+/).filter(f => !/possib|futur|proxim|perto|preparad|projeto|sem |nao (tem|possui|aceita)|espaco para|regiao/.test(f));
  return CHAVES.filter(([re]) => fr.some(f => new RegExp(re).test(f))).map(([, n]) => n);
}
function completar(im, info = {}, desc = '', extras = []) {
  const d = desc || im.descricao || '';
  const o = { ...im, descricao: d };
  const nSuite = contar(d, 'suites?'), nQ = contar(d, 'quartos?|dormitorios?|dorms?');
  if (!o.quartos) o.quartos = nQ;
  if (!o.suites) o.suites = nSuite;
  if (o.quartos && o.suites > o.quartos) o.suites = 0;
  if (!o.vagas) o.vagas = contar(d, 'vagas?');
  if (!o.banheiros) o.banheiros = info.bh > 0 && info.bh <= 15 ? info.bh : contar(d, 'banheiros?');
  // area: vale o que a descricao diz; sem isso, o cadastro, desde que nao brigue com a area total
  const ma = sa(d).match(/([\d.]+(?:,\d+)?)\s*m[²2]\s*(?:de\s*)?(?:area\s*)?(construid|privativ|util)/) || sa(d).match(/area (construid|privativ|util)[a-z ]*:?\s*([\d.]+(?:,\d+)?)\s*m[²2]/);
  const lote = /terreno|lote|chacara|sitio|fazenda|galpao/.test(sa(o.tipo));
  if (ma) {
    const [v, t] = /\d/.test(ma[1]) ? [ma[1], ma[2]] : [ma[2], ma[1]];
    const n = parseFloat(v.replace(/\.(?=\d{3})/g, '').replace(',', '.'));
    if (n >= 15 && n < 5000) { o.area = n; o.areaTipo = t; }
  } else if (!lote && ((info.at && o.area > info.at * 1.25) || (o.quartos >= 2 && o.area && o.area < 30))) { o.area = 0; }
  if (info.te >= 40 && info.te < 5e6 && Math.abs(info.te - (o.area || 0)) > 1) o.terreno = info.te;
  const mt = sa(d).match(/terreno[^\n]{0,20}?(\d{1,3}(?:[.,]\d+)?)\s*x\s*(\d{1,3}(?:[.,]\d+)?)/); if (mt) o.medidas = `${mt[1]} x ${mt[2]} m`;
  const tt = sa(d).match(/terreno[^\n]{0,30}?(\d[\d.]*(?:,\d+)?)\s*m[²2]/); if (tt) { const n = parseFloat(tt[1].replace(/\.(?=\d{3})/g, '').replace(',', '.')); if (n >= 40 && n < 5e6 && n !== o.area) o.terreno = n; }
  const c = info.cond || o.condominio || 0; o.condominio = c >= 30 && c <= Math.min(20000, (o.preco || 1e9) * 0.015) ? c : 0;
  if (info.iptu >= 10 && info.iptu <= (o.preco || 1e9) * 0.015) o.iptu = info.iptu;
  // o cadastro marca "piscina" ate quando o texto diz "possibilidade de piscina": nesse caso vale o texto
  const certas = palavras(d), confere = x => { const ch = CHAVES.find(([re]) => new RegExp(re).test(sa(x))); return !ch || !new RegExp(ch[0]).test(sa(d)) || certas.includes(ch[1]); };
  o.carac = [...(info.car || []), ...(extras || [])].filter(confere).map(x => NOMES[sa(x)] || x).concat(certas).filter((x, i, l) => l.findIndex(y => sa(y) === sa(x)) === i);
  return o;
}

const cache = {};
async function enriquecer(im, pegar) {
  const cod = String(im.codigo).replace(/^MH/, ''), nn = cod.replace(/\D/g, '').slice(-2).padStart(2, '0');
  const ler = async pasta => { const u = `https://www.jacksonpires.com/${pasta}/${nn}.json`; if (!cache[u]) { try { cache[u] = JSON.parse(await pegar(u)); } catch { try { cache[u] = JSON.parse(await pegar(u)); } catch (e) { console.log(`Aviso: sem ${pasta} de ${cod}: ${e.message}`); return {}; } } } return cache[u]; };
  const [desc, info] = [await ler('desc'), await ler('info')];
  const u = 'https://www.jacksonpires.com/carac.json'; if (!cache[u]) { try { cache[u] = JSON.parse(await pegar(u)); } catch { cache[u] = { nomes: [], d: {} }; } }
  const extras = (((cache[u].d || {})[cod] || [])[3] || []).map(i => cache[u].nomes[i]).filter(Boolean).map(x => x === 'Com piscina' ? 'Piscina' : x);
  return completar(im, info[cod] || {}, desc[cod] || '', extras);
}

function legendaCompleta(im, o) {
  const { cidade, link, corretor, creci, tags = [], gancho, tratada } = o;
  const t = im.tipo || 'Imóvel', ts = sa(t), ap = /apart|flat|studio|kit/.test(ts), lote = /terreno|lote/.test(ts);
  const nomeCondo = im.condo && sa(im.condo) !== sa(im.bairro) ? (/^(condom|residencial|resid\.|edif|villag|villa)/i.test(im.condo) ? im.condo : 'Condomínio ' + im.condo) : '';
  const semQ = !im.quartos;
  const g = gancho || `${t}${semQ ? '' : ` de ${pl(im.quartos, 'quarto', 'quartos')}`} em ${cidade} por ${real(im.preco)} 👀`;
  const ficha = [`🏠 ${t}`];
  if (im.area) ficha.push(`📐 ${m2(im.area)}${/constru/.test(im.areaTipo || '') ? ' de área construída' : /priv/.test(im.areaTipo || '') ? ' de área privativa' : lote ? ' de terreno' : ' de área útil'}`);
  if (im.terreno && !ap) ficha.push(`🌳 Terreno de ${m2(im.terreno)}${im.medidas ? ` (${im.medidas})` : ''}`); else if (im.medidas && !ap) ficha.push(`🌳 Terreno de ${im.medidas}`);
  if (im.quartos) ficha.push(`🛏 ${pl(im.quartos, 'quarto', 'quartos')}${im.suites ? `, sendo ${pl(im.suites, 'suíte', 'suítes')}` : ''}`); else if (im.suites) ficha.push(`🛏 ${pl(im.suites, 'suíte', 'suítes')}`);
  if (im.banheiros) ficha.push(`🚿 ${pl(im.banheiros, 'banheiro', 'banheiros')}`);
  if (im.vagas) ficha.push(`🚗 ${pl(im.vagas, 'vaga', 'vagas')}`);
  if (nomeCondo) ficha.push(`🏘 ${nomeCondo}`);
  ficha.push(`📍 ${im.bairro ? im.bairro + ', ' : ''}${cidade}/SP`);
  const { itens, frases } = lerDescricao(im.descricao);
  for (const e of im.extras || []) if (!itens.some(y => sa(y) === sa(e))) itens.push(e); // visto nas fotos e anotado em dados.json
  const tem = itens.filter(x => sa(x) !== sa(im.bairro) && !(im.terreno && /^(area do |dimensoes do |tamanho do )?terreno\b/.test(sa(x)) && /\d/.test(x)) && !(im.medidas && /^terreno/i.test(x) && /\d\s*x\s*\d/.test(x)));
  const visto = x => { const s = sa(x).replace(/s\b/g, ''); return tem.some(y => { const z = sa(y).replace(/s\b/g, ''); return z.includes(s) || (z.length > 5 && s.includes(z) && z.length > s.length * 0.6) || (/gourmet/.test(s) && /gourmet/.test(z)) || (/planejad/.test(s) && /planejad/.test(z)) || (/ar.condicionado/.test(s) && /ar.condicionado/.test(z)) || (/permuta/.test(s) && /permuta/.test(z)); }); };
  const perto = [], car = [], bairroTem = (im.carac || []).filter(x => PERTO.test(sa(x))).length >= 2;
  for (const x of im.carac || []) { if (PERTO.test(sa(x)) || (sa(x) === 'academia' && bairroTem && !nomeCondo && !ap)) perto.push(x); else if (!visto(x) && !(/lavabo/.test(sa(x)) && /lavabo/.test(sa(im.descricao)))) car.push(x); }
  for (const re of [/planejad/, /gourmet/, /ar.condicionado/, /quadra/, /portaria/, /servico|lavanderia/]) { const ig = car.filter(x => re.test(sa(x))); if (ig.length > 1) { const curtos = ig.filter(x => /^(armarios planejados|espaco gourmet|ar-condicionado|quadra|portaria|area de servico|quadra de esporte)$/.test(sa(x))); for (const c of curtos.slice(0, ig.length - 1)) car.splice(car.indexOf(c), 1); } }
  const valores = [`💰 Venda: ${real(im.preco)}`]; if (im.condominio) valores.push(`🏢 Condomínio: ${real(im.condominio)}`); if (im.iptu) valores.push(`📄 IPTU informado: ${real(im.iptu)}`);
  const montar = (nT, nC, nP, fr) => [
    g, '', 'O IMÓVEL', ...ficha,
    ...(tem.length && nT ? ['', lote ? 'DETALHES' : 'O QUE TEM', ...tem.slice(0, nT).map(x => '• ' + x)] : []),
    ...(car.length && nC ? ['', tem.length ? 'E MAIS' : 'O QUE TEM', ...(car.length > 5 ? [car.slice(0, nC).join(' · ')] : car.slice(0, nC).map(x => '• ' + x))] : []),
    ...(fr ? ['', fr] : []),
    ...(perto.length && nP ? ['', 'POR PERTO', perto.slice(0, nP).join(' · ')] : []),
    '', 'VALORES', ...valores, '',
    'Quer ver todas as fotos e agendar a visita?', `🔗 ${link}`, `Ou me chame no direct com o código ${im.codigo}.`, '',
    `${tratada ? 'Fotos com tratamento de imagem. Objetos soltos foram retirados. ' : ''}Valores e disponibilidade podem mudar. Confirme comigo antes da visita.`, '',
    `${corretor} · Corretor de Imóveis · CRECI ${creci}`, '', tags.join(' ')
  ].join('\n');
  let nT = 40, nC = 40, nP = 20, k = frases.length;
  const fr = () => frases.slice(0, k).map(f => f + '.').join(' ');
  let txt = montar(nT, nC, nP, fr());
  while (txt.length > LIMITE && k > 0) { k--; txt = montar(nT, nC, nP, fr()); }
  while (txt.length > LIMITE && nP > 5) { nP--; txt = montar(nT, nC, nP, ''); }
  while (txt.length > LIMITE && nC > 5) { nC--; txt = montar(nT, nC, nP, ''); }
  while (txt.length > LIMITE && nT > 5) { nT--; txt = montar(nT, nC, nP, ''); }
  return txt;
}
module.exports = { enriquecer, completar, lerDescricao, legendaCompleta };
