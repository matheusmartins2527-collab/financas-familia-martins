/*
 * Finanças Família Martins — lógica das tarefas agendadas (usada por index.js) (Cloud Functions 2ª geração, região europe-west3).
 *
 *  atualizarPrecos   todo dia 22:30 (Berlim): descobre o símbolo de cada ativo (pelo ISIN), busca os preços
 *                    de fechamento em EUR e lança os Sparplans do mês (registrados como "estimado").
 *  panoramaSemanal   segunda-feira 07:00: panorama de mercado da semana (Gemini + pesquisa no Google).
 *  panoramaMensal    dia 1º 07:00: panorama do mês.
 *
 * Dados por pessoa:  users/{uid}/data/inv  { assets:{id:{...}}, ops:{id:{...}}, plans:{id:{...}} }
 * Dados globais:     market/prices, market/panorama_week, market/panorama_month, market_history/{id}
 */
const logger = require("firebase-functions/logger");
const { initializeApp } = require("firebase-admin/app");
const { getFirestore, FieldValue } = require("firebase-admin/firestore");
const { GoogleGenAI } = require("@google/genai");

const { getApps } = require("firebase-admin/app");
if (!getApps().length) initializeApp();
const db = getFirestore();

const REGION = "europe-west3";
const TZ = "Europe/Berlin";
const PROJECT = process.env.GCLOUD_PROJECT || process.env.GCP_PROJECT || "financas-familia-martins";
const MODEL = "gemini-3.5-flash";
const UA = { "User-Agent": "Mozilla/5.0 (compatible; financas-familia/1.0)", "Accept": "application/json" };

/* ------------------------------------------------------------------ datas ---- */
const isoBerlin = (d = new Date()) => new Intl.DateTimeFormat("en-CA", { timeZone: TZ, year: "numeric", month: "2-digit", day: "2-digit" }).format(d);
const lastDay = (y, m) => new Date(Date.UTC(y, m, 0)).getUTCDate(); // m = 1..12

/* ---------------------------------------------------------- cotações (Yahoo) ---- */
async function getJson(url) {
  const r = await fetch(url, { headers: UA });
  if (!r.ok) throw new Error(`HTTP ${r.status} em ${url.split("?")[0]}`);
  return r.json();
}

/** Série diária de fechamento (até 6 meses) + metadados de um símbolo. */
async function chart(symbol) {
  const j = await getJson(`https://query1.finance.yahoo.com/v8/finance/chart/${encodeURIComponent(symbol)}?range=6mo&interval=1d`);
  const res = j && j.chart && j.chart.result && j.chart.result[0];
  if (!res) throw new Error(`sem dados para ${symbol}`);
  const ts = res.timestamp || [];
  const close = (((res.indicators || {}).quote || [])[0] || {}).close || [];
  const series = [];
  for (let i = 0; i < ts.length; i++) if (close[i] != null) series.push([isoBerlin(new Date(ts[i] * 1000)), close[i]]);
  const m = res.meta || {};
  const last = m.regularMarketPrice != null ? m.regularMarketPrice : (series.length ? series[series.length - 1][1] : null);
  return { symbol: m.symbol || symbol, currency: m.currency || "EUR", name: m.longName || m.shortName || symbol, price: last, series };
}

/** Descobre o símbolo do Yahoo para um ativo (prefere bolsas alemãs, em EUR). */
async function resolveTicker(asset) {
  if (asset.type === "crypto") {
    // aceita "Bitcoin", "Bitcoin (BTC)", "BTC", "Ethereum ETH", "XBT"...
    const map = { BITCOIN: "BTC", XBT: "BTC", ETHEREUM: "ETH", ETHER: "ETH", SOLANA: "SOL", CARDANO: "ADA", RIPPLE: "XRP", POLKADOT: "DOT",
      DOGECOIN: "DOGE", LITECOIN: "LTC", CHAINLINK: "LINK", AVALANCHE: "AVAX", POLYGON: "MATIC", TRON: "TRX", STELLAR: "XLM", BNB: "BNB", BINANCE: "BNB" };
    const raw = String(asset.symbol || "") + " " + String(asset.name || "");
    const cands = [];
    const paren = raw.match(/\(([A-Za-z]{2,6})\)/); if (paren) cands.push(paren[1].toUpperCase());
    for (const w of raw.toUpperCase().split(/[^A-Z]+/).filter(Boolean)) { if (map[w]) cands.push(map[w]); else if (w.length >= 2 && w.length <= 5) cands.push(w); }
    for (const c of [...new Set(cands)]) { try { const r = await chart(c + "-EUR"); if (r.price != null) return c + "-EUR"; } catch (e) { /* tenta o próximo */ } }
    // último recurso: busca do Yahoo por criptomoeda
    try {
      const j = await getJson(`https://query2.finance.yahoo.com/v1/finance/search?q=${encodeURIComponent(asset.name || asset.symbol || "")}&quotesCount=10&newsCount=0`);
      for (const x of (j.quotes || []).filter(x => x.quoteType === "CRYPTOCURRENCY" && x.symbol)) {
        const sym = x.symbol.replace(/-[A-Z]{3}$/, "-EUR");
        try { const r = await chart(sym); if (r.price != null) return sym; } catch (e) { /* tenta o próximo */ }
      }
    } catch (e) { /* sem busca */ }
    throw new Error(`criptomoeda não encontrada: ${asset.name || asset.symbol}`);
  }
  const queries = [asset.isin, asset.name].filter(Boolean);
  const found = new Map();
  for (const q of queries) {
    try {
      const j = await getJson(`https://query2.finance.yahoo.com/v1/finance/search?q=${encodeURIComponent(q)}&quotesCount=15&newsCount=0`);
      for (const x of j.quotes || []) if (x.symbol && ["EQUITY", "ETF", "MUTUALFUND"].includes(x.quoteType) && !found.has(x.symbol)) found.set(x.symbol, x);
    } catch (e) { /* tenta a próxima busca */ }
  }
  const rank = s => s.endsWith(".DE") ? 0 : s.endsWith(".F") ? 1 : /\.(MI|AS|PA|SG|DU|MU|BE|HM|HA|VI)$/.test(s) ? 2 : s.includes(".") ? 4 : 3;
  const cands = [...found.keys()].sort((a, b) => rank(a) - rank(b));
  let fallback = null;
  for (const sym of cands.slice(0, 8)) {
    try {
      const c = await chart(sym);
      if (c.price == null) continue;
      if (c.series.length >= 20) return sym; // precisa de histórico para o preço do dia do Sparplan
      fallback = fallback || sym;
    } catch (e) { /* tenta o próximo */ }
  }
  if (fallback) return fallback;
  throw new Error(`símbolo não encontrado para ${asset.isin || asset.name}`);
}

/** Converte valores para EUR (USD, GBP/GBp, CHF) usando o câmbio do Yahoo. */
async function fxToEur(currency, cache) {
  if (!currency || currency === "EUR") return 1;
  const cur = currency === "GBp" || currency === "GBX" ? "GBP" : currency;
  const pence = currency === "GBp" || currency === "GBX" ? 0.01 : 1;
  if (!(cur in cache)) {
    const c = await chart(`EUR${cur}=X`); // quanto vale 1 EUR na moeda
    cache[cur] = c.price ? 1 / c.price : null;
  }
  return cache[cur] == null ? null : cache[cur] * pence;
}

/* ------------------------------------------------------- atualizar preços ---- */
/** Atualiza símbolos, preços e Sparplans. Sem argumento: todas as pessoas; com onlyRef: só aquela carteira. */
async function runPrices(onlyRef) {
  const today = isoBerlin();
  const invs = [];
  if (onlyRef) {
    const snap = await onlyRef.get();
    if (snap.exists) invs.push({ ref: snap.ref, data: snap.data() || {} });
  } else {
    const userRefs = await db.collection("users").listDocuments();
    for (const u of userRefs) {
      const snap = await u.collection("data").doc("inv").get();
      if (snap.exists) invs.push({ ref: snap.ref, data: snap.data() || {} });
    }
  }

  // 1) símbolos que faltam
  const tickers = new Set();
  for (const inv of invs) {
    const patch = {};
    for (const [id, a] of Object.entries(inv.data.assets || {})) {
      if (!a || a.type === "cash") continue;
      if (!a.ticker) {
        try { const t = await resolveTicker(a); patch[`assets.${id}.ticker`] = t; patch[`assets.${id}.tickerError`] = FieldValue.delete(); a.ticker = t; }
        catch (e) { patch[`assets.${id}.tickerError`] = String(e.message || e).slice(0, 160); logger.warn("ticker", id, e.message); }
      }
      if (a.ticker) tickers.add(a.ticker);
    }
    if (Object.keys(patch).length) await inv.ref.update(patch);
  }

  // 2) preços em EUR
  const fx = {}; const quotes = {};
  for (const t of tickers) {
    try {
      const c = await chart(t);
      const k = await fxToEur(c.currency, fx);
      if (k == null) throw new Error(`sem câmbio ${c.currency}`);
      const series = c.series.slice(-130).map(([d, v]) => [d, +(v * k).toFixed(4)]);
      const prev = series.length > 1 ? series[series.length - 2][1] : null;
      const price = +(c.price * k).toFixed(4);
      quotes[t.replace(/\./g, "_")] = { symbol: t, name: c.name, price, currency: "EUR", source_currency: c.currency,
        date: series.length ? series[series.length - 1][0] : today, changePct: prev ? +((price / prev - 1) * 100).toFixed(2) : null, series };
    } catch (e) { logger.warn("preço", t, e.message); }
  }
  const prevDoc = (await db.doc("market/prices").get()).data() || {};
  await db.doc("market/prices").set({ quotes: { ...(prevDoc.quotes || {}), ...quotes }, updatedAt: new Date().toISOString() });
  const allQuotes = { ...(prevDoc.quotes || {}), ...quotes };

  // histórico completo por ativo (cresce todo dia; market/prices guarda só ~6 meses)
  for (const [key, q] of Object.entries(quotes)) {
    try {
      const ref = db.doc(`market_hist/${key}`);
      const old = ((await ref.get()).data() || {}).series || [];
      const byDate = new Map(old.map(p => [p.d, p.v]));
      for (const [d, v] of q.series) byDate.set(d, v);
      const series = [...byDate.entries()].sort((a, b) => a[0] < b[0] ? -1 : 1).map(([d, v]) => ({ d, v }));
      await ref.set({ symbol: q.symbol, currency: "EUR", series, updatedAt: new Date().toISOString() });
    } catch (e) { logger.warn("histórico", key, e.message); }
  }

  // 3) Sparplans do mês
  const [y, m, d] = today.split("-").map(Number);
  const ym = today.slice(0, 7);
  for (const inv of invs) {
    const ops = inv.data.ops || {};
    const patch = {};
    for (const [pid, p] of Object.entries(inv.data.plans || {})) {
      if (!p || !p.active || !p.asset || !(p.amount > 0)) continue;
      const due = `${ym}-${String(Math.min(p.day || 1, lastDay(y, m))).padStart(2, "0")}`;
      if (today < due || (p.start && due < p.start)) continue;
      const exists = Object.values(ops).some(o => o && o.plan === pid && String(o.date || "").slice(0, 7) === ym);
      if (exists) continue;
      const a = (inv.data.assets || {})[p.asset] || {};
      const q = a.ticker ? allQuotes[a.ticker.replace(/\./g, "_")] : null;
      let price = null;
      if (q && q.series) { const after = q.series.find(([dd]) => dd >= due); price = after ? after[1] : q.price; }
      const id = "sp" + ym.replace("-", "") + pid;
      patch[`ops.${id}`] = { type: "buy", asset: p.asset, date: due, amount: +p.amount, price: price, qty: price ? +(p.amount / price).toFixed(6) : null,
        fee: 0, tax: 0, source: "sparplan", estimated: true, plan: pid, createdAt: Date.now() };
    }
    // completa cotas de Sparplans estimados que ainda não tinham preço
    for (const [oid, o] of Object.entries(ops)) {
      if (!o || !o.estimated || o.qty || !o.asset) continue;
      const a = (inv.data.assets || {})[o.asset] || {};
      const q = a.ticker ? allQuotes[a.ticker.replace(/\./g, "_")] : null;
      const after = q && q.series ? q.series.find(([dd]) => dd >= o.date) : null;
      if (after) { patch[`ops.${oid}.price`] = after[1]; patch[`ops.${oid}.qty`] = +(o.amount / after[1]).toFixed(6); }
    }
    if (Object.keys(patch).length) await inv.ref.update(patch);
  }
  logger.info("preços atualizados", { tickers: tickers.size, cotados: Object.keys(quotes).length });
}

/* ------------------------------------------------------------- panorama ---- */
function panoramaPrompt(period, today) {
  const p = period === "week" ? "da SEMANA (últimos 7 dias e o que esperar para os próximos 7)" : "do MÊS (último mês e o que esperar para o próximo)";
  return `Hoje é ${today}. Você escreve o panorama de investimentos ${p} para uma família que mora na Alemanha (Dresden), investe em EUR pela corretora Trade Republic, faz aportes mensais (Sparplan) e tem perfil de risco MODERADO (base em ETFs amplos, um pouco de renda fixa e uma parte pequena em cripto). Escreva em português do Brasil, claro e direto, sem jargão desnecessário.

Pesquise na internet (Google) as notícias e dados MAIS RECENTES e cubra:
1. O que aconteceu no mundo que mexeu com os mercados (juros do BCE e do Fed, inflação, economia da Europa/EUA/China, geopolítica, resultados de grandes empresas).
2. Ações e ETFs: MSCI World / FTSE All-World, S&P 500, Europa (Stoxx 600/DAX), mercados emergentes, tecnologia.
3. Cripto: Bitcoin, Ethereum e o que está movendo o setor.
4. Renda fixa e opções mais seguras na Europa: taxa do BCE, Bundesanleihen, ETFs de títulos/money market em EUR, juros de conta remunerada (Tagesgeld) e da Trade Republic.
5. Ideias para estudar, organizadas por risco (baixo, médio, alto), coerentes com o perfil moderado e com aportes mensais. Prefira ETFs UCITS disponíveis na Alemanha e informe o ISIN quando tiver certeza.

Regras: é um panorama informativo, NÃO uma recomendação personalizada; não prometa retorno; cite números com a data; se algo for incerto, diga.

Responda SOMENTE com um JSON válido (sem markdown, sem texto antes ou depois) neste formato:
{"titulo":"frase curta que resume o período","resumo":["3 a 6 frases curtas com o essencial"],
 "mercados":[{"area":"Ações/ETFs|Cripto|Renda fixa|Economia","tendencia":"alta|baixa|lateral|misto","texto":"2-3 frases com números e datas"}],
 "ideias":[{"titulo":"nome da ideia","risco":"baixo|médio|alto","tipo":"ETF|Renda fixa|Cripto|Ação|Conta remunerada","porque":"1-2 frases","exemplos":[{"nome":"nome do produto","isin":"ISIN ou vazio"}]}],
 "atencao":["2 a 4 riscos ou pontos de atenção"],
 "sparplan":"1-2 frases sobre como o período afeta quem faz aportes mensais"}`;
}

function parseJson(txt) {
  try { return JSON.parse(txt); } catch (e) { /* tenta extrair */ }
  const m = String(txt || "").match(/\{[\s\S]*\}/);
  if (m) return JSON.parse(m[0]);
  throw new Error("resposta sem JSON");
}

async function runPanorama(period) {
  const today = isoBerlin();
  const ai = new GoogleGenAI({ vertexai: true, project: PROJECT, location: "global" });
  let data = null, fontes = [];
  for (let tentativa = 1; tentativa <= 3; tentativa++) {
    const resp = await ai.models.generateContent({
      model: MODEL,
      contents: panoramaPrompt(period, today),
      config: { tools: [{ googleSearch: {} }], temperature: 0.4, maxOutputTokens: 8192 },
    });
    try { data = parseJson(resp.text); } catch (e) { logger.warn("panorama sem JSON", { tentativa }); continue; }
    const cand = (resp.candidates || [])[0] || {};
    const chunks = ((cand.groundingMetadata || {}).groundingChunks || []).map(c => c.web).filter(w => w && w.uri && /^https:\/\//.test(w.uri));
    const seen = new Set(); fontes = [];
    for (const w of chunks) { const k = w.title || w.uri; if (seen.has(k)) continue; seen.add(k); fontes.push({ titulo: w.title || w.domain || "fonte", url: w.uri }); if (fontes.length >= 12) break; }
    if (fontes.length) break; // só aceita o panorama se a pesquisa no Google trouxe fontes
    logger.warn("panorama sem fontes, repetindo", { tentativa });
  }
  if (!data) throw new Error("não foi possível gerar o panorama");
  const doc = { ...data, fontes, periodo: period, geradoEm: new Date().toISOString(), data: today, modelo: MODEL };
  await db.doc(`market/panorama_${period}`).set(doc);
  await db.doc(`market_history/${period}_${today}`).set(doc);
  logger.info("panorama salvo", { period, ideias: (data.ideias || []).length, fontes: fontes.length });
}

/** Há algo que a carteira precisa agora (ativo sem símbolo, Sparplan do mês ainda não lançado, cotas faltando)? */
function needsWork(data) {
  const today = isoBerlin(); const ym = today.slice(0, 7);
  const [y, m] = today.split("-").map(Number);
  const assets = data.assets || {}; const ops = data.ops || {};
  if (Object.values(assets).some(a => a && a.type !== "cash" && !a.ticker && !a.tickerError)) return true;
  if (Object.values(ops).some(o => o && o.estimated && !o.qty)) return true;
  for (const [pid, p] of Object.entries(data.plans || {})) {
    if (!p || !p.active || !p.asset || !(p.amount > 0)) continue;
    const due = `${ym}-${String(Math.min(p.day || 1, lastDay(y, m))).padStart(2, "0")}`;
    if (today >= due && !(p.start && due < p.start) && !Object.values(ops).some(o => o && o.plan === pid && String(o.date || "").slice(0, 7) === ym)) return true;
  }
  return false;
}

module.exports = { needsWork, runPrices, runPanorama, chart, resolveTicker, panoramaPrompt, parseJson, REGION, TZ };
