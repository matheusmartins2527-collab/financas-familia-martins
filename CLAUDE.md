# Finanças Família Martins — instruções para o Claude

App de controle financeiro familiar. Responda ao usuário em **português do Brasil**.

## Como o código é organizado

- `src/app-claude.html` é a **fonte principal** (versão artefato claude.ai). Edite aqui.
- `public/index.html` é **gerado** — não edite à mão. Gere com:
  `python3 tools/build_firebase.py src/app-claude.html public/index.html`
- `tools/build_firebase.py` adapta a fonte para o Firebase (login Google/e-mail, Firestore, download de arquivos). Mudanças só da versão Firebase vão nele.
- Textos de interface ficam em português; a tradução alemã está no dicionário `DE`/`DEP` dentro da fonte (e no build para telas só do Firebase). Toda frase nova precisa de entrada em alemão.

## Publicar

```bash
firebase deploy --only hosting,firestore:rules --project financas-familia-martins
```

Depois da publicação, atualize `docs/HISTORICO.md` e faça commit.

## Ambiente na nuvem (Claude Code)

- Nas sessões na nuvem, o `gcloud` vem com `CLOUDSDK_AUTH_ACCESS_TOKEN` definido; para usar o login pessoal do usuário rode `env -u CLOUDSDK_AUTH_ACCESS_TOKEN gcloud ...`.
- Login em sessão nova: `firebase login --no-localhost` e `gcloud auth login --no-launch-browser` (o usuário abre o link e devolve o código).
- Não coloque o e-mail pessoal do usuário em commits; use o endereço noreply do GitHub.

## Leitura por IA

- Gemini `gemini-3.5-flash` em `europe-west3`, via Firebase AI Logic (função `makeAI` em `tools/build_firebase.py`). Detalhes em `docs/ARQUITETURA.md`.

## Investimentos

- Tarefas agendadas em `functions/` (lógica em `functions/lib.js`); publicar com `firebase deploy --only functions` (rode `npm install` em `functions/` antes). Detalhes em `docs/ARQUITETURA.md`.
- Testar código das funções aqui exige `NODE_USE_ENV_PROXY=1 NODE_EXTRA_CA_CERTS=/root/.ccr/ca-bundle.crt` (o `fetch` do Node não usa o proxy por padrão).
- O panorama é informativo, nunca recomendação personalizada; manter o aviso na tela.

## Dados e segurança

- Firestore: `users/{uid}/data/cfg` e `users/{uid}/data/m{AAAA-MM}` (um documento por mês). Lista de acesso em `admin/members` (campo `emails`).
- Nunca relaxe `firestore.rules` sem pedido explícito.
- Backup diário do Firestore (7 dias) — ver `docs/BACKUP-E-RESTAURACAO.md`.
