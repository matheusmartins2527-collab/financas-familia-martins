# Publicar uma nova versão

1. Edite a fonte `src/app-claude.html` (ou peça ao Claude).
2. Gere a versão Firebase:

```bash
python3 tools/build_firebase.py src/app-claude.html public/index.html
```

3. Publique o site:

```bash
firebase deploy --only hosting
```

Para publicar também as tarefas do Google Cloud (pasta `functions/`; rode `npm install` dentro dela antes):

```bash
firebase deploy --only functions
```

Para publicar também as regras de segurança:

```bash
firebase deploy --only hosting,firestore:rules
```

4. Faça commit e push no GitHub.

O build grava a versão em `public/version.json`. Celulares e PCs com o app aberto (inclusive o atalho da tela inicial) recarregam sozinhos na próxima vez que o app voltar para a tela, ou em até 10 minutos.

Voltar para a versão anterior do site: console do Firebase → Hosting → histórico de versões → **Reverter**.
