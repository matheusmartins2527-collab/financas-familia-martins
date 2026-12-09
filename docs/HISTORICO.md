# Histórico de mudanças

## 09/12/2026 — logo da marca

- Logo **MM em alta** (proposta A) aplicado na barra lateral, topo do celular, tela de login, aba do navegador e ícone da tela inicial.
- Arquivos da marca em `brand/` (SVG e PNG, com e sem nome, fundo claro e escuro).
- Ícones renomeados para `icon-mm*` para o Safari não reaproveitar o ícone antigo em cache. No iPhone, o ícone da tela inicial só muda apagando o atalho e adicionando de novo.

## 09/12/2026 — gráficos de evolução e Renda fixa

- Gráfico **Evolução** na aba Investimentos: valor × investido ao longo do tempo (área verde = rendimento, vermelha = perda), carteira inteira ou cada investimento, períodos 1M, 3M, 6M, 1A e Tudo.
- Detalhe de cada ativo com cotas, preço médio, investido, valor atual, resultado, dividendos/juros e gráfico próprio.
- Novo tipo **Renda fixa** (ETFs de títulos, money market, overnight) na divisão da carteira e na leitura de comprovantes.
- Carteira mostra o **preço médio** de cada ativo; novos aportes no mesmo ativo somam cotas e custo.
- Histórico completo de preços em `market_hist/{símbolo}` (cresce todo dia; antes só 6 meses).

## 09/12/2026 — correção: preço de criptomoedas

- Bitcoin cadastrado como "Bitcoin (BTC)" pelo comprovante não achava preço (a busca tentava "BITCO-EUR"), e o app mostrava o valor de compra no lugar do atual.
- Agora a identificação de cripto aceita símbolo entre parênteses, nome ou símbolo em qualquer posição (Bitcoin, BTC, XBT, Ethereum, ETH, Solana, Cardano…) e, por último, a busca de criptomoedas do Yahoo.
- Testado com 7 variações de nome; o Bitcoin da carteira real passou a usar BTC-EUR.

## 09/12/2026 — aba Investimentos e barra lateral no celular

- **Barra vertical à esquerda também no celular** (antes ficava embaixo).
- Nova aba **Investimentos**: valor atual, investido, resultado, rendimentos no ano; carteira com divisão por tipo; Sparplans; Sparer-Pauschbetrag; histórico de operações.
- **Prints e comprovantes** da Trade Republic (imagem ou PDF) lidos pelo Gemini, com revisão antes de salvar; posições existentes entram como "posição inicial".
- **Sparplan automático**: lançado todo mês com o preço de fechamento (estimado); o comprovante substitui a estimativa.
- **Panorama de mercado** semanal (segunda 07:00) e mensal (dia 1º 07:00) gerado no Google Cloud pelo Gemini com pesquisa no Google, perfil moderado, com fontes e aviso de que não é recomendação.
- Preços diários (22:30) do Yahoo Finance em EUR, preferindo Xetra (ex.: VWCE.DE, SXR8.DE, NVD.DE, BTC-EUR).
- Nova categoria **Investimentos** (transferências para a corretora) fora dos gastos; Painel mostra "investido no mês".
- Ambiente na nuvem próprio do projeto (`financas-familia-martins`) com os endereços do Firebase e do Yahoo Finance.
- Testado: tela com dados simulados (PC e celular), panorama real com 12 fontes, e na nuvem uma carteira de teste teve símbolo, preço e Sparplan lançados sozinhos (apagada depois).

## 28/11/2026 — variações de nome e gastos × entradas

- Variações do mesmo nome agora combinam (ex.: "DREWAG Stadtwerke", "DREWAG Stadtwerke Dresden" e "DREW AG - Stadtwerke Dresden"): a primeira palavra pode ser início da outra (mín. 4 letras) e a segunda palavra, se houver nas duas, precisa ser igual.
- "Aplicar também…" só altera lançamentos do mesmo tipo (gasto com gasto, entrada com entrada): um reembolso da mesma empresa não vira despesa.
- Observação: a conta de luz aparece como DREWAG até julho/2026 e como SachsenEnergie a partir de agosto (nomes diferentes, cada um com sua regra).

## 28/11/2026 — categoria aplicada a todos os meses e regras automáticas

- Ao trocar a categoria de um lançamento, a opção (já marcada) **"Aplicar também aos outros N lançamentos de X"** atualiza o mesmo estabelecimento em todos os meses de uma vez.
- O app memoriza a regra (ex.: SachsenEnergie → Moradia) e aplica nos próximos extratos e recibos importados e ao digitar a descrição num lançamento manual.
- Lista de **Regras automáticas** em Orçamentos → Categorias, com opção de apagar. Renomear ou remover uma categoria atualiza as regras.
- Comparação de nomes ignora sufixos e palavras genéricas (GmbH, AG, PayPal, cidade…): "SachsenEnergie" = "SachsenEnergie AG", "Picnic" = "PAYPAL *PICNIC GMBH"; "Dr. Schmidt" ≠ "Dr. Müller".

## 27/11/2026 — nome do app no topo do celular

- No celular, o topo mostra **Finanças Família Martins** (antes "Painel de Matheus"); a seção aberta fica indicada pela aba acesa embaixo.

## 27/11/2026 — leitura automática liberada

- Causa do bloqueio do Gemini: conta de faturamento em **período de teste gratuito**. Feito o upgrade para conta completa (créditos de teste mantidos).
- Teste completo pelo mesmo caminho do app: extrato PDF fictício com 6 transações, todas corretas (fatura do cartão como Transferências), em 2,4 s; foto de recibo fictícia (REWE, 12,46 €, 4 itens) em 2,0 s.

## 27/11/2026 — atualização automática do atalho do celular

- Corrigido: o endereço principal (`/`) era entregue com `cache-control: max-age=3600` (o celular guardava a página por até 1 hora). Agora `/`, `*.html` e o manifesto usam `no-cache`, e `version.json` usa `no-store`.
- Cada publicação gera um número de versão (`public/version.json`). O app confere a versão ao voltar para a tela (atalho que estava em segundo plano) e a cada 10 minutos; se houver versão nova, recarrega sozinho — ou mostra um aviso se houver formulário aberto.

## 27/11/2026 — botão Atualizar

- Ícone discreto de **Atualizar** (setas circulares) no topo, no PC e no celular: recarrega o app com os dados e a versão mais recentes, mantendo a seção e o mês abertos.
- No PC, as ferramentas da seção ficam numa segunda linha do topo, em qualquer largura de tela (antes o idioma podia ser empurrado para baixo).

## 27/11/2026 — detalhe de entradas e saídas

- No Painel, os cartões **Entradas**, **Saídas** e **Dinheiro vivo** abrem um painel com todos os lançamentos do mês: total, divisão por categoria (com %), filtro por categoria e ordenação por data ou por valor.
- Transferências (ex.: pagamento da fatura do cartão) ficam fora do total, com aviso.
- Datas agora aparecem como "Qua., 18 de nov." (antes "18 De Nov.").

## 27/11/2026 — layouts para PC e celular

- **PC (a partir de 1100 px):** barra lateral larga com nomes completos; no topo, título da seção, mês e as ferramentas da seção (novo lançamento, foto de recibo, extrato PDF, exportar CSV, salvar orçamentos).
- **Tablet (761–1099 px):** barra de ícones à esquerda.
- **Celular (até 760 px):** abas embaixo no estilo iPhone com o botão **+** central para adicionar; topo compacto; idioma e "Sair" no menu **⋯**.
- O seletor de mês só aparece nas seções que usam mês (Painel, Lançamentos, Orçamentos).
- Publicado no Firebase e na versão claude.ai.

## 27/11/2026 — leitura de PDF e foto com Gemini

- Leitura automática de extratos PDF e fotos de recibos com **Gemini 3.5 Flash** (Firebase AI Logic, backend Vertex AI em Frankfurt), só para usuários logados.
- O Gemini 2.5 Flash, escolhido inicialmente, não está disponível para projetos novos.
- Teste com extrato fictício: todas as transações corretas, inclusive a fatura do cartão como "Transferências".
- Pendente: o Google ainda recusa a maioria dos pedidos por causa da conta de cobrança (ver PENDENCIAS).

## 27/11/2026 — login com Google

- Botão **Entrar com Google** e caixa **Manter conectado** na tela de login (PT e DE).
- Links de confirmação de e-mail e de nova senha tratados também dentro do app (aceita links alterados por programas de e-mail).
- Testado no site publicado: a janela de login do Google abre sem erro de configuração.

## 27/11/2026 — versão Firebase

- Projeto Firebase/Google Cloud `financas-familia-martins` criado; plano Blaze; alerta de orçamento de 5 €/mês.
- Firestore em `europe-west3` (Frankfurt); backup diário com retenção de 7 dias.
- Login com e-mail e senha, confirmação de e-mail, recuperação de senha, lista de e-mails liberados.
- Regras de segurança: cada pessoa só acessa os próprios dados; testadas com conta não autorizada (403).
- Site publicado em https://financas-familia-martins.web.app.
- Backup em arquivo JSON (exportar/importar), também na versão claude.ai, para migrar os dados.
- Leitura automática de PDF/foto desativada nesta versão até a escolha da IA (Gemini ou Claude).

## Antes, na versão claude.ai (artefato)

- App inicial: importação de extratos PDF e fotos de recibos com IA, revisão antes de lançar, painel com gráficos, orçamentos, login pela conta claude.ai, sincronização em tempo real.
- Visual "liquid glass" e barra de ícones à esquerda.
- Regra para não contar duas vezes as compras do cartão de crédito (pagamento da fatura no extrato = Transferências).
- Importação de vários PDFs de uma vez; categorias editáveis.
- Tradução para alemão e aba **Ano** com grupos da Steuererklärung e CSV em formato alemão.
- Armazenamento por mês (sem o limite de 1.000 lançamentos).
- Novo nome: Finanças Família Martins.
