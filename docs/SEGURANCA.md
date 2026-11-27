# Segurança e acesso

## Como o acesso funciona

1. A pessoa entra com a **conta Google** (recomendado) ou cria conta com e-mail e senha (mínimo de 8 caracteres).
2. Com e-mail e senha, precisa **confirmar o e-mail** pelo link enviado. Contas Google já vêm confirmadas.
3. O e-mail precisa estar na lista **`admin/members`**. Sem isso, o app mostra "ainda não tem acesso".
4. Cada pessoa só lê e grava os próprios dados (`users/{seu uid}/...`).

Isso impede que alguém que descubra o endereço do site crie uma conta e use o banco, e impede que alguém se cadastre com o seu e-mail antes de você (sem confirmar o e-mail não há acesso).

Teste de 27/11/2026: uma conta não confirmada e fora da lista recebeu **HTTP 403** ao tentar ler os próprios dados e a lista de membros; sem login, também 403. A conta de teste foi apagada em seguida.

## Liberar uma pessoa da família

**Pelo console:** Firestore → coleção `admin` → documento `members` → campo `emails` → adicionar o e-mail **em minúsculas**.

**Pelo terminal:** a lista enviada **substitui** a atual, então inclua todos os e-mails.

```bash
TOKEN=$(gcloud auth print-access-token)
curl -X PATCH -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  "https://firestore.googleapis.com/v1/projects/financas-familia-martins/databases/(default)/documents/admin/members?updateMask.fieldPaths=emails" \
  -d '{"fields":{"emails":{"arrayValue":{"values":[{"stringValue":"pessoa1@exemplo.com"},{"stringValue":"pessoa2@exemplo.com"}]}}}}'
```

## "Manter conectado"

- **Marcado** (padrão): a sessão fica salva no navegador e o app abre já logado, até tocar em **Sair**.
- **Desmarcado**: a sessão dura só enquanto a aba/janela estiver aberta. Use em computadores de outras pessoas.

## Outros cuidados

- A `apiKey` dentro de `public/index.html` **não é segredo**: ela é pública em todo app web Firebase. A proteção vem das regras do Firestore.
- Cabeçalhos de segurança no Hosting: `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy`.
- O site tem `noindex` (não aparece em buscadores).
- Os PDFs e fotos não são guardados; só os lançamentos.
- A leitura por IA só aceita pedidos de usuários logados (testado: sem login → 401). Os extratos são processados pelo Gemini no Vertex AI em Frankfurt; no plano pago o Google não usa os dados para treinar modelos.
- Alerta de orçamento de 5 €/mês no projeto (só avisa por e-mail, não bloqueia cobranças).
- Use senha forte e única; troque pelo link "Esqueci a senha" se desconfiar de algo.
