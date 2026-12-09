# Arquitetura

## Componentes

| Peça | Serviço | Detalhe |
|---|---|---|
| Site | Firebase Hosting | Um único `public/index.html` (HTML, CSS e JS, sem etapa de build de JavaScript). |
| Login | Firebase Authentication | Google (janela pop-up, com redirecionamento se o pop-up for bloqueado) e e-mail/senha; e-mail confirmado obrigatório; persistência LOCAL ("Manter conectado") ou SESSION. |
| Banco | Cloud Firestore (modo nativo) | Região `europe-west3` (Frankfurt). Atualização em tempo real entre celular e notebook; cache offline no navegador. |
| Backup | Backups agendados do Firestore | Diário, retenção de 7 dias. |
| Leitura de PDF/foto | Firebase AI Logic → Vertex AI | Modelo `gemini-3.5-flash`, região `europe-west3` (Frankfurt), "raciocínio" desligado (`thinkingBudget: 0`), resposta em JSON. Só aceita pedidos de usuários logados (`trafficFilter.firebaseAuthRequired`). |
| Bibliotecas (CDN) | gstatic / cdnjs | Firebase JS SDK 10.14.1 (compat), Chart.js 4.4.1, pdf.js 3.11.174. |

## Modelo de dados

```
admin/members                    { emails: [ ...e-mails liberados, em minúsculas ] }   ← só pelo console/gcloud
users/{uid}/data/cfg             { budgets, currency, categories:{gasto[], ganho[]}, tax, lang }
users/{uid}/data/m2026-10        { kind:"month", month:"2026-10", tx:{ <id>: lançamento, ... } }
```

**Um documento por mês** com todos os lançamentos daquele mês, para economizar leituras e não depender da quantidade de documentos. Limite do Firestore: 1 MiB por documento (bem mais de mil lançamentos por mês).

Lançamento (`tx.<id>`):

| Campo | Tipo | Exemplo |
|---|---|---|
| `date` | `YYYY-MM-DD` | `2026-10-17` |
| `desc` | texto | `Netto` |
| `amount` | número (negativo = saída) | `-12.46` |
| `category` | texto | `Mercado` |
| `account` | `banco` \| `dinheiro` | `banco` |
| `source` | `pdf` \| `foto` \| `manual` | `pdf` |
| `items` | lista `{name, price}` (recibos) | |
| `hash` | data, valor e descrição normalizada (detecção de duplicados) | |
| `createdAt`, `updatedAt` | milissegundos | |

Gravações usam `set(..., {merge: true})` no documento do mês; excluir um lançamento grava `FieldValue.delete()` no campo `tx.<id>`.

## Regras automáticas de categoria

- `users/{uid}/data/cfg.rules`: mapa `{ chaveDoEstabelecimento: categoria }`.
- Chave = até 2 palavras da descrição em minúsculas, sem acentos, números, pontuação e palavras genéricas (`merchantKey`); duas chaves combinam se forem iguais, ou se a primeira palavra de uma for igual ou início da outra (mín. 4 letras) e, quando ambas têm segunda palavra, ela for igual (`sameMerchant`). Só lançamentos do mesmo sinal (gasto/entrada) são alterados juntos.
- Aplicadas em `cleanTx` (importação de PDF/foto) e ao digitar a descrição de um lançamento manual. Transferências não são sobrescritas.

## Regras de negócio importantes

- A categoria **Transferências** não conta como gasto nem como ganho. Exemplo: o pagamento da fatura do cartão de crédito no extrato da conta, para não contar duas vezes as compras do Mastercard.
- Categorias fixas: **Outros** e **Transferências**.
- Os nomes das categorias são guardados em português; a tradução para alemão é só na tela.

## Leitura por IA (versão Firebase)

- O PDF é lido no navegador (pdf.js); só o **texto** vai para a IA. PDFs escaneados (sem texto) e fotos de recibos vão como imagem (JPEG reduzido para no máximo 1800 px).
- Pedido: `POST https://firebasevertexai.googleapis.com/v1beta/projects/financas-familia-martins/locations/europe-west3/publishers/google/models/gemini-3.5-flash:generateContent`, com os mesmos cabeçalhos do SDK oficial `firebase/ai` (`x-goog-api-key`, `X-Firebase-Appid`, `Authorization: Firebase <token de login>`). O app usa o SDK "compat", que não tem o módulo de IA, por isso a chamada é feita com `fetch` (função `makeAI` em `tools/build_firebase.py`).
- Os modelos Gemini 2.5 não estão disponíveis para projetos novos; por isso o modelo é o 3.5 Flash. O Flash-Lite 3.5 não está disponível para o projeto.
- Configuração do AI Logic (`projects/financas-familia-martins/locations/global/config`): `trafficFilter.firebaseAuthRequired = true`. APIs ativadas: `firebasevertexai.googleapis.com`, `aiplatform.googleapis.com` (e `generativelanguage.googleapis.com`, não usada: exige créditos pré-pagos no AI Studio).

## Investimentos

**Dados por pessoa** (`users/{uid}/data/inv`):

```
assets: { <id>: { name, isin, type: etf|bond|stock|crypto|other, ticker, tickerError } }
ops:    { <id>: { type: buy|sell|div|interest, asset, date, amount, qty, price, fee, tax, source: manual|comprovante|inicial|sparplan, estimated, plan } }
plans:  { <id>: { asset, amount, day, start, active } }
```

**Dados globais** (só o servidor grava; leitura para membros): `market/prices` (cotações em EUR + 6 meses de fechamento), `market_hist/{símbolo}` (todos os fechamentos desde o primeiro dia, `series: [{d, v}]`), `market/panorama_week`, `market/panorama_month`, histórico dos panoramas em `market_history/`.

Gráfico de evolução: para cada dia, soma cotas × fechamento (último disponível) de cada ativo e compara com o custo acumulado (custo médio).

**Tarefas no Google Cloud** (`functions/`, Cloud Functions 2ª geração, `europe-west3`):

| Função | Quando | O que faz |
|---|---|---|
| `atualizarPrecos` | todo dia 22:30 (Berlim) | descobre o símbolo pelo ISIN (Yahoo Finance, prefere Xetra/EUR), busca preços, converte para EUR, lança os Sparplans do mês como "estimado" |
| `carteiraAlterada` | quando `inv` muda | faz o mesmo na hora para aquela carteira, só se houver pendência |
| `panoramaSemanal` | segunda 07:00 | Gemini 3.5 Flash + pesquisa no Google → panorama da semana (perfil moderado); repete se vier sem fontes |
| `panoramaMensal` | dia 1º 07:00 | idem, panorama do mês |

Rodar uma tarefa na hora: `gcloud scheduler jobs run firebase-schedule-panoramaSemanal-europe-west3 --location europe-west3`.

Cálculos no app: custo médio por ativo; venda gera ganho realizado; Sparer-Pauschbetrag usado = ganhos realizados no ano + dividendos + juros (estimativa simples, sem Teilfreistellung/Vorabpauschale). A categoria **Investimentos** (dinheiro enviado à corretora) fica fora dos gastos e aparece no Painel como "investido no mês".

## Duas versões do mesmo app

- `src/app-claude.html` é a versão que roda como artefato na claude.ai (login pela conta claude.ai, leitura de PDF/foto pelo Claude embutido).
- `tools/build_firebase.py` transforma essa fonte na versão Firebase (`public/index.html`): troca o banco do artefato pelo Firestore, acrescenta a tela de login e o download normal de arquivos, e desativa a leitura por IA até ela ser configurada.
