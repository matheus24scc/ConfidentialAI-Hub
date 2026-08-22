"""Mascara e-mails, telefones e CPF em texto via regex."""

from __future__ import annotations

import re

# Ordem importa: e-mail antes de telefone/CPF para evitar falso positivo.
_PATTERNS = {
    "email": (
        re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"),
        "REDACTED_EMAIL",
    ),
    "phone": (
        re.compile(
            r"(?:\+?55\s?)?(?:\(?\d{2}\)?\s?)?\d{4,5}-?\d{4}"
        ),
        "REDACTED_PHONE",
    ),
    "cpf": (
        re.compile(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b"),
        "REDACTED_CPF",
    ),
}


class Redactor:
    """Mascara dados pessoais (PII) em um texto."""

    def redact(self, text: str) -> tuple[str, dict[str, int]]:
        """Retorna (texto_mascarado, contagem_por_tipo)."""
        counts: dict[str, int] = {}
        for label, (pat, repl) in _PATTERNS.items():
            n = sum(1 for _ in pat.finditer(text))
            if n:
                counts[label] = n
                text = pat.sub(repl, text)
        return text, counts

    def has_pii(self, text: str) -> bool:
        return any(
            pat.search(text) for _, (pat, _) in _PATTERNS.items()
        )
