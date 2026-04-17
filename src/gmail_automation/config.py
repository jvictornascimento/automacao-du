"""Carregamento de configuracoes do projeto."""

from __future__ import annotations

import os
import time
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(slots=True)
class EmailSettings:
    """Configuracoes padrao do email."""

    subject: str


DEFAULT_EMAIL_BODY = """Bom dia!

Tudo bem?

Sou Eduardo Diniz, da Stratun Consulting. Atuamos com consultoria de gestao nas areas financeira, administrativa, de compras e planejamento estrategico.

Nossa abordagem e pratica e objetiva: entendemos a realidade de cada empresa, identificamos os pontos que merecem atencao e propomos caminhos concretos, sem processos que engessam a operacao e sem solucoes genericas.

Para facilitar nosso primeiro contato, estou enviando em anexo o nosso Briefing Empresarial.

Gostaria de agendar uma conversa para entender melhor o momento da sua empresa. Qual horario seria mais conveniente para voce?

Atenciosamente;"""
DEFAULT_SEND_DELAY_SECONDS = 2.0


def load_recipients(project_root: Path) -> list[str]:
    """Carrega destinatarios do arquivo texto, separados por ponto e virgula."""
    recipients_path = project_root / "destinatarios.txt"

    if not recipients_path.exists():
        raise FileNotFoundError(
            "Arquivo destinatarios.txt nao encontrado na raiz do projeto."
        )

    content = recipients_path.read_text(encoding="utf-8").strip()
    recipients = [email.strip() for email in content.split(";") if email.strip()]

    if not recipients:
        raise ValueError(
            "Nenhum destinatario valido encontrado em destinatarios.txt."
        )

    return recipients


def load_sent_recipients(project_root: Path) -> set[str]:
    """Carrega os destinatarios ja enviados do arquivo de controle."""
    sent_path = project_root / "enviados.txt"

    if not sent_path.exists():
        sent_path.touch()
        return set()

    return {
        email.strip()
        for email in sent_path.read_text(encoding="utf-8").splitlines()
        if email.strip()
    }


def append_sent_recipient(project_root: Path, recipient: str) -> None:
    """Registra um destinatario como enviado no arquivo de controle."""
    sent_path = project_root / "enviados.txt"

    if not sent_path.exists():
        sent_path.touch()

    with sent_path.open("a", encoding="utf-8") as file:
        file.write(f"{recipient}\n")


def load_pdf_attachment(project_root: Path) -> Path:
    """Localiza o unico PDF disponivel na raiz do projeto."""
    pdf_files = sorted(project_root.glob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError(
            "Nenhum arquivo .pdf encontrado na raiz do projeto."
        )

    if len(pdf_files) > 1:
        pdf_names = ", ".join(path.name for path in pdf_files)
        raise ValueError(
            "Mais de um arquivo .pdf encontrado na raiz do projeto: "
            f"{pdf_names}. Deixe apenas um PDF para anexar."
        )

    return pdf_files[0]


def get_send_delay_seconds() -> float:
    """Retorna o intervalo entre envios."""
    raw_value = os.getenv("GMAIL_SEND_DELAY_SECONDS", "").strip()
    if not raw_value:
        return DEFAULT_SEND_DELAY_SECONDS

    delay = float(raw_value)
    if delay < 0:
        raise ValueError("GMAIL_SEND_DELAY_SECONDS nao pode ser negativo.")
    return delay


def wait_between_sends(delay_seconds: float) -> None:
    """Aplica pausa entre envios."""
    if delay_seconds > 0:
        time.sleep(delay_seconds)


def load_settings(project_root: Path) -> EmailSettings:
    """Carrega configuracoes do .env."""
    load_dotenv(project_root / ".env")

    return EmailSettings(
        subject=os.getenv("GMAIL_SUBJECT", "Email automatizado").strip(),
    )
