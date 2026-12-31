/* jacksonpires.com · contador de acessos. So soma totais por dia: nao guarda nome, IP nem cookie de ninguem. */
(function () {
  var P = "fernandabrandao-ab276", S = "jacksonpires";
  var B = "projects/" + P + "/databases/(default)/documents";
  var D = B + "/sites/" + S + "/acessos/";
  var API = window.JP_API || "https://firestore.googleapis.com/v1/";
  var ua = navigator.userAgent || "", eu = document.currentScript;
  /* nao conta: copia do site em outro endereco, robos e o proprio Jackson (quem ja entrou no painel) */
  var off = !/^(www\.)?jacksonpires\.com$|^jacksonpires(--mapa-[a-z0-9]+)?\.(web\.app|firebaseapp\.com)$/.test(location.hostname) ||
    navigator.webdriver === true ||
    /bot|crawl|spider|slurp|headless|lighthouse|pagespeed|gtmetrix|pingdom|prerender|phantom|facebookexternalhit|whatsapp\/|preview/i.test(ua.replace(/cubot/ig, ""));
  if (window.JP_TESTE) off = false;
  try { if (localStorage.getItem("jp_admin") === "1") off = true; } catch (e) {}

  function hoje() { return new Date(Date.now() - 3 * 3600e3).toISOString().slice(0, 10); }
  function soma(caminho, ks) {
    return { update: { name: caminho, fields: {} }, updateMask: { fieldPaths: [] },
      updateTransforms: ks.map(function (k) { return { fieldPath: k, increment: { integerValue: "1" } }; }) };
  }
  function manda(ws) {
    if (off || !ws.length) return;
    try {
      fetch(API + B + ":commit", { method: "POST", keepalive: true,
        headers: { "Content-Type": "application/json" }, body: JSON.stringify({ writes: ws }) }).catch(function () {});
    } catch (e) {}
  }
  function limpa(ks) { return (ks || []).filter(function (k, n, L) { return k && /^[a-z0-9]{1,5}$/.test(k) && L.indexOf(k) === n; }); }
  function idIm(c) { return String(c || "").replace(/[^A-Za-z0-9_-]/g, "_").slice(0, 80); }

  /* de onde a pessoa veio (uma vez por visita) */
  function origem() {
    var q = location.search + "&" + location.hash, r = (document.referrer || "").toLowerCase(), h = "";
    var m = /[?&]utm_source=([^&#]+)/i.exec(q), u = "";
    try { u = m ? decodeURIComponent(m[1]).toLowerCase() : ""; } catch (e) {}
    try { h = r ? new URL(r).hostname : ""; } catch (e) {}
    if (h && /^(www\.)?jacksonpires\.com$|^jacksonpires\.(web\.app|firebaseapp\.com)$/.test(h)) h = "";
    var s = u || h;
    if (/[?&](gclid|gbraid|wbraid)=/.test(q)) return "op";
    if (/^(perfilgoogle|perfil-google|gmb|gbp|maps|googlemaps)$/.test(u) || /(^|\.)maps\./.test(h) || /\.apps\.maps$/.test(h)) return "om";
    if (/instagram/.test(s) || /Instagram/i.test(ua) || (!s && /[?&]igsh(id)?=/.test(q))) return "oi";
    if (/tiktok/.test(s) || /musical_ly|Bytedance|TikTok/i.test(ua)) return "ot";
    if (/whatsapp|wa\.me|^zap$/.test(s)) return "ow";
    if (/facebook|(^|\.)fb\.|messenger/.test(s) || /FBAN|FBAV/i.test(ua) || (!s && /[?&]fbclid=/.test(q))) return "of";
    if (/youtube|youtu\.be/.test(s)) return "oy";
    if (/linkedin|lnkd\.in/.test(s)) return "ol";
    if (/chatgpt|openai|perplexity|claude\.ai|gemini|copilot/.test(s)) return "oa";
    if (/(^|\.)google\./.test(s) || s === "google") return "og";
    if (/bing\.|duckduckgo|yahoo\.|brave\.|ecosia|yandex/.test(s)) return "ob";
    return s ? "oo" : "od";
  }

  var atual = null;
  var JP = {
    /* soma chaves no dia de hoje */
    c: function (ks) { ks = limpa(ks); if (ks.length) manda([soma(D + hoje(), ks)]); },
    /* uma pagina foi aberta: tipo = ph (inicio), pb (busca), pi (imovel), ps (simulador), pe (guias e listas), pl (links, Cacau Park, Isabelle), pm (mapa 3D), p4 (nao encontrada) */
    pagina: function (tipo, im) {
      var ks = ["pg"], ws = [], dia = hoje();
      if (tipo) ks.push(tipo);
      try {
        if (!sessionStorage.getItem("jp_v")) {
          sessionStorage.setItem("jp_v", "1");
          ks.push("v", origem(), /Mobi|Android|iPhone|iPad|iPod/i.test(ua) ? "mob" : "desk", "h" + ((new Date().getUTCHours() + 21) % 24));
        }
      } catch (e) {}
      atual = im ? idIm(im) : null;
      if (atual) {
        var vistos = [];
        try { vistos = JSON.parse(sessionStorage.getItem("jp_im") || "[]"); } catch (e) {}
        if (vistos.indexOf(atual) < 0) {
          vistos.push(atual);
          try { sessionStorage.setItem("jp_im", JSON.stringify(vistos.slice(-200))); } catch (e) {}
          ws.push(soma(D + dia + "/im/" + atual, ["n"]));
        }
      }
      ws.unshift(soma(D + dia, limpa(ks)));
      manda(ws);
    },
    /* mapa 3D: b bairro aberto, l lancamento, v video, t bairro do trabalho. Conta uma vez por visita */
    mapa: function (t, nome) {
      var s = String(nome || ""); if (s.normalize) s = s.normalize("NFD").replace(/[\u0300-\u036f]/g, "");
      s = s.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 70);
      if (!/^[blvt]$/.test(t) || !s) return;
      var c = t + "_" + s, L = [];
      try { L = JSON.parse(sessionStorage.getItem("jp_mp") || "[]"); } catch (e) {}
      if (L.indexOf(c) >= 0) return; L.push(c);
      try { sessionStorage.setItem("jp_mp", JSON.stringify(L.slice(-300))); } catch (e) {}
      manda([soma(D + hoje() + "/mapa/" + c, ["n"])]);
    },
    /* a pessoa clicou para falar no WhatsApp */
    zap: function () {
      var dia = hoje(), ws = [soma(D + dia, ["ct"])];
      if (atual) ws.push(soma(D + dia + "/im/" + atual, ["z"]));
      manda(ws);
    }
  };
  window.JP = JP;

  document.addEventListener("click", function (e) {
    var a = e.target && e.target.closest && e.target.closest('a[href*="wa.me"],a[href*="api.whatsapp.com"]');
    if (a) JP.zap();
  }, true);

  /* o que o site pediu antes deste arquivo chegar */
  var fila = window.JPq || [];
  window.JPq = null;
  fila.forEach(function (a) { try { JP[a[0]].apply(JP, a[1] || []); } catch (e) {} });

  /* paginas simples avisam sozinhas: <script src="/jp.js" defer data-pg="pe" data-im="WD123"> */
  if (eu && eu.dataset && eu.dataset.pg) JP.pagina(eu.dataset.pg, eu.dataset.im || "");
})();
