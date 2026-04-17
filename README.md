# Automacao de email com Gmail API

Projeto Python para enviar emails pelo terminal de um Mac usando a API do Gmail com OAuth 2.0.

## Requisitos

- Python 3.10+
- Conta Google com Gmail habilitado
- Projeto no Google Cloud com Gmail API ativada
- Arquivo `credentials.json` na raiz do projeto

## Instalacao

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## Configuracao no Google Cloud

1. Crie um projeto no Google Cloud.
2. Ative a Gmail API.
3. Configure a tela de consentimento OAuth.
4. Crie uma credencial OAuth do tipo `Desktop app`.
5. Baixe o arquivo JSON e renomeie para `credentials.json`.
6. Coloque esse arquivo na raiz do projeto.

## Configuracao do email

Preencha o `.env`:

```env
GMAIL_SUBJECT=Teste de envio automatizado
GMAIL_SEND_DELAY_SECONDS=2
```

Preencha o arquivo `destinatarios.txt` com todos os emails separados por `;`:

```txt
contato1@empresa.com; contato2@empresa.com; contato3@empresa.com
```

O campo `From` nao precisa ser definido no script. O Gmail usa a conta autenticada no OAuth.
O corpo do email e fixo no codigo com a mensagem comercial de apresentacao.
Os emails sao enviados um por vez, nunca todos juntos no mesmo `To`.
O anexo e descoberto automaticamente na raiz do projeto pelo arquivo com extensao `.pdf`, usando o nome real do arquivo encontrado.
O intervalo entre envios e configurado por `GMAIL_SEND_DELAY_SECONDS`.

## Uso

Primeira execucao:

```bash
python3 main.py
```

Na primeira vez, o navegador padrao do Mac abre para autorizar a conta Google. Se houver mais de uma conta logada, o Google permite escolher a conta durante a autorizacao. Depois disso, o projeto salva um `token.json` para reutilizar nas proximas execucoes.

Se quiser forcar uma nova autorizacao e escolher outra conta no navegador:

```bash
python3 main.py --reautenticar
```

Tambem e possivel sobrescrever os dados no terminal:

```bash
python3 main.py --to pessoa@empresa.com --subject "Assunto"
```

Durante a execucao, o terminal mostra feedback em tempo real, incluindo:

```txt
Enviando para : exemplo@email.com
Enviado a : exemplo@email.com
Message ID : 18c...
```

## Controle de enviados

O projeto usa o arquivo `enviados.txt` na raiz para registrar cada destinatario logo apos um envio com sucesso.

- Se `enviados.txt` nao existir, ele e criado automaticamente.
- Antes de enviar para o proximo destinatario, o script verifica esse arquivo em memoria para evitar reenvio.
- Se ocorrer erro no meio do processamento, os destinatarios ja registrados em `enviados.txt` nao serao enviados novamente na proxima execucao.

## Cadencia entre envios

- A documentacao oficial do Gmail API nao define um tempo fixo obrigatorio entre um envio e outro para evitar spam.
- A documentacao oficial informa que `messages.send` consome 100 unidades de cota, com limite de 15.000 unidades por minuto por usuario.
- Isso equivale a um teto teorico de 150 envios por minuto por usuario pela API.
- O projeto usa `2` segundos entre envios por padrao, uma escolha conservadora de implementacao para reduzir risco operacional.
- Em caso de erro temporario como `429` ou `5xx`, o script aplica `exponential backoff`, conforme recomendado pela documentacao oficial.

## Anexo PDF

- O projeto procura um arquivo `.pdf` diretamente na raiz da pasta.
- O nome do arquivo nao precisa ser fixo. Pode variar com mes, ano ou qualquer outra nomenclatura.
- O anexo e enviado com o nome real do arquivo encontrado.
- Se nao houver nenhum `.pdf`, o script falha antes de iniciar os envios.
- Se houver mais de um `.pdf` na raiz, o script falha para evitar anexar o arquivo errado.

## Estrutura

- `main.py`: ponto de entrada para rodar no terminal.
- `src/gmail_automation/cli.py`: argumentos do CLI.
- `src/gmail_automation/gmail_client.py`: autenticacao OAuth e envio pela Gmail API.
- `src/gmail_automation/config.py`: leitura do `.env`.
- `destinatarios.txt`: lista de emails separados por `;`.
- `enviados.txt`: controle dos destinatarios ja processados com sucesso.

## Observacoes

- O script usa o escopo `gmail.send`, suficiente para envio de emails.
- `credentials.json`, `token.json` e `.env` ficam fora do versionamento.
- O exemplo original do Google para rascunho foi adaptado aqui para envio real de email.
