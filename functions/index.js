/*
 * Finanças Família Martins — tarefas agendadas (Cloud Functions 2ª geração, região europe-west3).
 *   atualizarPrecos  todo dia 22:30 (Berlim): símbolos, preços em EUR e Sparplans do mês
 *   panoramaSemanal  segunda-feira 07:00: panorama da semana (Gemini + pesquisa no Google)
 *   panoramaMensal   dia 1º 07:00: panorama do mês
 *   carteiraAlterada quando a carteira muda: símbolo/preço de ativos novos e Sparplan do mês na hora
 * A lógica fica em lib.js.
 */
const { onSchedule } = require("firebase-functions/v2/scheduler");
const { onDocumentWritten } = require("firebase-functions/v2/firestore");
const logger = require("firebase-functions/logger");
const { runPrices, runPanorama, needsWork, REGION, TZ } = require("./lib");

exports.atualizarPrecos = onSchedule({ schedule: "30 22 * * *", timeZone: TZ, region: REGION, timeoutSeconds: 300, memory: "512MiB", retryCount: 1 }, async () => { await runPrices(); });
exports.panoramaSemanal = onSchedule({ schedule: "0 7 * * 1", timeZone: TZ, region: REGION, timeoutSeconds: 540, memory: "512MiB", retryCount: 2 }, async () => { await runPanorama("week"); });
exports.panoramaMensal = onSchedule({ schedule: "0 7 1 * *", timeZone: TZ, region: REGION, timeoutSeconds: 540, memory: "512MiB", retryCount: 2 }, async () => { await runPanorama("month"); });

// Quando a carteira muda (ex.: ativo novo vindo de um print), busca símbolo/preço e lança o Sparplan na hora.
// Só age se houver trabalho pendente, para não entrar em laço com as próprias gravações.
exports.carteiraAlterada = onDocumentWritten({ document: "users/{uid}/data/inv", region: REGION, timeoutSeconds: 120, memory: "512MiB" }, async (event) => {
  const after = event.data && event.data.after;
  if (!after || !after.exists) return;
  if (!needsWork(after.data() || {})) return;
  logger.info("carteira com pendências, atualizando", { uid: event.params.uid });
  await runPrices(after.ref);
});
