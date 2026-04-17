"""Carregamento de configuracoes do projeto."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(slots=True)
class EmailSettings:
    """Configuracoes padrao do email."""

    to: str
    subject: str
    body: str


def load_settings(project_root: Path) -> EmailSettings:
    """Carrega configuracoes do .env."""
    load_dotenv(project_root / ".env")

    return EmailSettings(
        to=os.getenv("GMAIL_TO", "").strip(),
        subject=os.getenv("GMAIL_SUBJECT", "Email automatizado").strip(),
        body=os.getenv("GMAIL_BODY", "Email enviado via automacao Python.").strip(),
    )
