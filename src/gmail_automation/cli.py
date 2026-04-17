"""CLI para disparo de email."""

from __future__ import annotations

import argparse
from pathlib import Path


def parse_args() -> argparse.Namespace:
    """Define argumentos de linha de comando."""
    parser = argparse.ArgumentParser(
        description="Envia emails com Gmail API via terminal."
    )
    parser.add_argument("--to", help="Sobrescreve o destinatario configurado.")
    parser.add_argument("--subject", help="Sobrescreve o assunto configurado.")
    parser.add_argument(
        "--reautenticar",
        action="store_true",
        help="Forca nova autorizacao no navegador e ignora o token salvo.",
    )
    return parser.parse_args()


def main() -> int:
    """Executa o CLI."""
    args = parse_args()

    from gmail_automation.config import DEFAULT_EMAIL_BODY, load_settings
    from gmail_automation.gmail_client import build_gmail_service, send_email

    project_root = Path(__file__).resolve().parents[2]
    settings = load_settings(project_root)

    service = build_gmail_service(project_root, force_reauth=args.reautenticar)
    result = send_email(
        service=service,
        to=args.to or settings.to,
        subject=args.subject or settings.subject,
        body=DEFAULT_EMAIL_BODY,
    )

    print(f"Email enviado com sucesso. Message ID: {result['id']}")
    return 0
