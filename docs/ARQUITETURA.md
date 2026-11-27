# Arquitetura

## Componentes

| Peça | Serviço | Detalhe |
|---|---|---|
| Site | Firebase Hosting | Um único `public/index.html` (HTML, CSS e JS, sem etapa de build de JavaScript). |
| Login | Firebase Authentication | Google (janela pop-up, com redirecionamento se o pop-up for bloqueado) e e-mail/senha; e-mail confirmado obrigatório; persistência LOCAL ("Manter conectado") ou SESSION. |
| Banco | Cloud Firestore (modo nativo) | Região `europe-west3` (Frankfurt). Atualização em tempo real entre celular e notebook; cache offline no navegador. |
| Backup | Backups agendados do Firestore | Diário, retenção de 7 dias. |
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

## Regras de negócio importantes

- A categoria **Transferências** não conta como gasto nem como ganho. Exemplo: o pagamento da fatura do cartão de crédito no extrato da conta, para não contar duas vezes as compras do Mastercard.
- Categorias fixas: **Outros** e **Transferências**.
- Os nomes das categorias são guardados em português; a tradução para alemão é só na tela.

## Duas versões do mesmo app

- `src/app-claude.html` é a versão que roda como artefato na claude.ai (login pela conta claude.ai, leitura de PDF/foto pelo Claude embutido).
- `tools/build_firebase.py` transforma essa fonte na versão Firebase (`public/index.html`): troca o banco do artefato pelo Firestore, acrescenta a tela de login e o download normal de arquivos, e desativa a leitura por IA até ela ser configurada.
