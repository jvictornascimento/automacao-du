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

## Proximos passos

1. Criar o app OAuth no Google Cloud para aplicativo de desktop.
2. Baixar o `credentials.json` e colocar na raiz do projeto.
3. Ajustar os dados do email no `.env`.
4. Executar o script para autorizar a conta e enviar o email.
