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


DEFAULT_EMAIL_BODY = """Bom dia!

Tudo bem?

Sou Eduardo Diniz, da Stratun Consulting. Atuamos com consultoria de gestao nas areas financeira, administrativa, de compras e planejamento estrategico.

Nossa abordagem e pratica e objetiva: entendemos a realidade de cada empresa, identificamos os pontos que merecem atencao e propomos caminhos concretos, sem processos que engessam a operacao e sem solucoes genericas.

Para facilitar nosso primeiro contato, estou enviando em anexo o nosso Briefing Empresarial.

Gostaria de agendar uma conversa para entender melhor o momento da sua empresa. Qual horario seria mais conveniente para voce?

Atenciosamente;"""


def load_settings(project_root: Path) -> EmailSettings:
    """Carrega configuracoes do .env."""
    load_dotenv(project_root / ".env")

    return EmailSettings(
        to=os.getenv("GMAIL_TO", "").strip(),
        subject=os.getenv("GMAIL_SUBJECT", "Email automatizado").strip(),
    )
