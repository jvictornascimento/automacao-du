"""Integracao com a API do Gmail."""

from __future__ import annotations

import base64
from email.message import EmailMessage
from pathlib import Path
import time

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

SCOPES = ["https://www.googleapis.com/auth/gmail.send"]
RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}
MAX_SEND_ATTEMPTS = 5


def build_gmail_service(project_root: Path, force_reauth: bool = False):
    """Cria um cliente autenticado da API do Gmail."""
    credentials_path = project_root / "credentials.json"
    token_path = project_root / "token.json"

    if not credentials_path.exists():
        raise FileNotFoundError(
            "Arquivo credentials.json nao encontrado na raiz do projeto."
        )

    creds = None
    if token_path.exists() and not force_reauth:
        creds = Credentials.from_authorized_user_file(token_path, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(credentials_path, SCOPES)
            creds = flow.run_local_server(
                port=0,
                authorization_prompt_message=(
                    "Abrindo o navegador para autorizar a conta Google que enviara os emails."
                ),
                success_message=(
                    "Autorizacao concluida. Volte para o terminal para continuar."
                ),
                open_browser=True,
                prompt="consent",
            )

        token_path.write_text(creds.to_json(), encoding="utf-8")

    return build("gmail", "v1", credentials=creds)


def send_email(
    *,
    service,
    to: str,
    subject: str,
    body: str,
    attachment_path: Path,
) -> dict:
    """Envia um email pela conta autenticada."""
    if not to:
        raise ValueError("Defina ao menos um destinatario no arquivo ou use --to.")

    message = EmailMessage()
    message["To"] = to
    message["Subject"] = subject
    message.set_content(body)
    message.add_attachment(
        attachment_path.read_bytes(),
        maintype="application",
        subtype="pdf",
        filename=attachment_path.name,
    )

    encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
    payload = {"raw": encoded_message}

    for attempt in range(1, MAX_SEND_ATTEMPTS + 1):
        try:
            return (
                service.users()
                .messages()
                .send(userId="me", body=payload)
                .execute()
            )
        except HttpError as error:
            status_code = getattr(error.resp, "status", None)
            if status_code not in RETRYABLE_STATUS_CODES or attempt == MAX_SEND_ATTEMPTS:
                raise RuntimeError(
                    f"Erro ao enviar email via Gmail API: {error}"
                ) from error

            backoff_seconds = float(2 ** (attempt - 1))
            print(
                "Falha temporaria ao enviar "
                f"para {to}. Tentando novamente em {backoff_seconds:.1f}s..."
            )
            time.sleep(backoff_seconds)

    raise RuntimeError("Nao foi possivel enviar o email apos varias tentativas.")
