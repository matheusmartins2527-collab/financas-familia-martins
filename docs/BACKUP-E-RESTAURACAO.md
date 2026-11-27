# Backup e restauração

## Backup automático diário (Firestore)

Configurado em 27/11/2026:

```bash
gcloud firestore backups schedules create --database='(default)' --recurrence=daily --retention=7d
```

- Roda uma vez por dia; cada backup fica guardado por **7 dias**.
- Ver no console: https://console.cloud.google.com/firestore/databases/-default-/backups?project=financas-familia-martins

Listar o agendamento e os backups:

```bash
gcloud firestore backups schedules list --database='(default)'
```

```bash
gcloud firestore backups list --format="table(name, database, state, snapshotTime)"
```

Aumentar a retenção (exemplo: 4 semanas):

```bash
gcloud firestore backups schedules update --database='(default)' --backup-schedule=ID_DO_AGENDAMENTO --retention=4w
```

## Restaurar

Um backup é restaurado **em um banco novo**; o banco atual não é sobrescrito:

```bash
gcloud firestore databases restore \
  --source-backup=projects/financas-familia-martins/locations/europe-west3/backups/ID_DO_BACKUP \
  --destination-database=restaurado-AAAAMMDD
```

Depois confira os dados no console (banco `restaurado-AAAAMMDD`) e peça ajuda para copiar de volta o que for necessário.

## Backup manual em arquivo (JSON)

No app: **Orçamentos → Backup dos dados → Exportar backup**. Gera `backup-financas-martins-AAAA-MM-DD.json` com todos os lançamentos, categorias, orçamentos e grupos fiscais.

**Importar backup** acrescenta e atualiza, nunca apaga.

Se um dia a leitura automática mostrar "ainda não foi liberada pelo Google (conta de cobrança)", confira em https://console.cloud.google.com/billing se a conta de faturamento está ativa e sem pendências.

Recomendação: exportar um JSON por mês e guardar no computador ou na nuvem pessoal.
