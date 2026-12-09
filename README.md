# Finanças Família Martins

Controle financeiro da família: lançamentos do banco e em dinheiro, gráficos, orçamentos por categoria e resumo anual para a Steuererklärung, em português e alemão.

- **Site:** https://financas-familia-martins.web.app
- **Console Firebase:** https://console.firebase.google.com/project/financas-familia-martins/overview
- **Projeto Google Cloud:** `financas-familia-martins` (Firestore em `europe-west3`, Frankfurt)

## O que o app faz

| Área | Funções |
|---|---|
| Login | Conta Google ou e-mail e senha (Firebase Authentication), "Manter conectado", confirmação de e-mail, recuperação de senha. Só e-mails liberados acessam os dados. |
| Painel | Entradas, saídas, saldo e dinheiro vivo do mês; gastos por categoria; gasto acumulado × mês anterior; entradas × saídas dos últimos 6 meses. |
| Lançamentos | Lista por dia, busca e filtros, edição, exclusão, lançamento manual, CSV do mês. |
| Adicionar | Extratos PDF e fotos de recibos lidos pelo Gemini 3.5 Flash (Firebase AI Logic, processado em Frankfurt), revisão antes de lançar, lançamento manual. |
| Orçamentos | Categorias editáveis (gastos/ganhos), limite mensal por categoria, backup JSON (exportar/importar). |
| Ano | Totais do ano, por categoria e mês a mês; grupos da Steuererklärung (Werbungskosten etc.); CSV em formato alemão. |
| Investimentos | Carteira (Trade Republic) com preços diários, resultado, Sparplans registrados sozinhos, prints/comprovantes lidos por IA, vendas, dividendos e juros, Sparer-Pauschbetrag; panorama de mercado semanal e mensal gerado por IA com pesquisa no Google. |
| Idiomas | Português e alemão (botão PT/DE). |

## Estrutura do repositório

```
public/                 Site publicado no Firebase Hosting (gerado — não editar à mão)
  index.html            App completo (HTML + CSS + JS)
  icon.svg, icon-*.png  Ícones
  manifest.webmanifest  Para "Adicionar à tela inicial"
src/app-claude.html     Fonte principal do app (versão claude.ai, artefato)
tools/build_firebase.py Gera public/index.html a partir de src/app-claude.html
functions/              Tarefas agendadas no Google Cloud (preços, Sparplan, panorama)
firestore.rules         Regras de segurança do banco
firebase.json           Configuração de hosting e Firestore
docs/                   Documentação
brand/                  Logo e arquivos da marca (ver brand/README.md)
```

## Comandos mais usados

Gerar o site a partir da fonte:

```bash
python3 tools/build_firebase.py src/app-claude.html public/index.html
```

Publicar:

```bash
firebase deploy --only hosting,firestore:rules
```

## Documentação

- [Instalação no Windows](docs/INSTALACAO-WINDOWS.md)
- [Arquitetura e dados](docs/ARQUITETURA.md)
- [Segurança e acesso da família](docs/SEGURANCA.md)
- [Backup e restauração](docs/BACKUP-E-RESTAURACAO.md)
- [Publicar uma nova versão](docs/DEPLOY.md)
- [Migrar dados da versão claude.ai](docs/MIGRACAO.md)
- [Histórico de mudanças](docs/HISTORICO.md)
- [Pendências e próximos passos](docs/PENDENCIAS.md)
