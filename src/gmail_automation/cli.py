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

    from gmail_automation.config import (
        DEFAULT_EMAIL_BODY,
        append_sent_recipient,
        get_send_delay_seconds,
        load_pdf_attachment,
        load_recipients,
        load_sent_recipients,
        load_settings,
        wait_between_sends,
    )
    from gmail_automation.gmail_client import build_gmail_service, send_email

    project_root = Path(__file__).resolve().parents[2]
    settings = load_settings(project_root)
    attachment_path = load_pdf_attachment(project_root)
    send_delay_seconds = get_send_delay_seconds()
    recipients = [args.to] if args.to else load_recipients(project_root)
    sent_recipients = load_sent_recipients(project_root)

    service = build_gmail_service(project_root, force_reauth=args.reautenticar)
    sent_count = 0
    skipped_count = 0
    pending_recipients = [recipient for recipient in recipients if recipient not in sent_recipients]

    for recipient in recipients:
        if recipient in sent_recipients:
            print(f"Pulando {recipient}: email ja registrado em enviados.txt.")
            skipped_count += 1
            continue

        print(f"Enviando para : {recipient}")
        result = send_email(
            service=service,
            to=recipient,
            subject=args.subject or settings.subject,
            body=DEFAULT_EMAIL_BODY,
            attachment_path=attachment_path,
        )
        append_sent_recipient(project_root, recipient)
        sent_recipients.add(recipient)
        sent_count += 1
        print(f"Enviado a : {recipient}")
        print(f"Message ID : {result['id']}")

        is_last_pending = sent_count >= len(pending_recipients)
        if not is_last_pending and send_delay_seconds > 0:
            print(f"Aguardando {send_delay_seconds:.1f}s antes do proximo envio...")
            wait_between_sends(send_delay_seconds)

    print(
        f"Processamento concluido. Enviados: {sent_count}. Pulados: {skipped_count}."
    )
    return 0
