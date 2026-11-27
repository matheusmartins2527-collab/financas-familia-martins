# Histórico de mudanças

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
