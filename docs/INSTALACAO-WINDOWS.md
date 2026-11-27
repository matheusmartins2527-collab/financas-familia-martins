# Instalação das ferramentas no Windows

Feito em 27/11/2026 no notebook (Windows). Todos os comandos no **PowerShell**.

## 1. Node.js 24 (LTS)

Use a versão **24**. O Firebase CLI suporta oficialmente Node 20, 22 e 24; com o Node 26 aparece o aviso `EBADENGINE`.

1. Baixe o instalador: https://nodejs.org/dist/v24.22.3/node-v24.22.3-x64.msi (ou em nodejs.org/en/download escolha **v24**, Windows, x64, "Windows Installer (.msi)").
2. Instale com as opções padrão.
3. Feche e abra o PowerShell e confira: `node -v` → `v24.x`.

Se `node` não for reconhecido logo após instalar, atualize o PATH da janela atual:

```powershell
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")
```

## 2. Git

```powershell
winget install Git.Git
```

## 3. Google Cloud CLI (gcloud)

```powershell
winget install Google.CloudSDK
```

## 4. Firebase CLI

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
npm install -g firebase-tools --allow-scripts=protobufjs,re2
```

## 5. Login

```powershell
firebase login
gcloud init
gcloud config set project financas-familia-martins
```

## Verificação

```powershell
node -v
git --version
gcloud --version
firebase --version
```

Versões em 27/11/2026: Node 24.22.3, Firebase CLI 15.37.0, Google Cloud SDK 594.0.1.

## Problemas que já tivemos

| Sintoma | Causa | Solução |
|---|---|---|
| `npm não é reconhecido` | PowerShell aberto antes da instalação do Node | Fechar e abrir o PowerShell, ou usar o comando de PATH acima |
| `EBADENGINE ... node: '20 \|\| 22 \|\| 24'` | Node 26 instalado | Desinstalar o Node 26 e instalar o 24 |
| `fnm não é reconhecido` | O bloco de comandos do site usa o gerenciador `fnm` | Usar o instalador `.msi` em vez do `fnm` |

## Rodando pela sessão do Claude na nuvem

Também é possível rodar tudo pela sessão do Claude Code na nuvem. Lá foram liberados no ambiente os endereços `auth.firebase.tools`, `firebase.tools` e `firebase-public.firebaseio.com`, e o login é feito por código (`firebase login --no-localhost` e `gcloud auth login --no-launch-browser`). O login vale só para aquela sessão.
