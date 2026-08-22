"""Testes do redator de PII."""

from confidentialai_hub.redactor import Redactor


def test_email_redacted():
    text, counts = Redactor().redact("Fale com joana@exemplo.com por favor")
    assert "joana@exemplo.com" not in text
    assert "REDACTED_EMAIL" in text
    assert counts.get("email") == 1


def test_cpf_redacted():
    text, counts = Redactor().redact("CPF 123.456.789-00 ok")
    assert "123.456.789-00" not in text
    assert "REDACTED_CPF" in text
    assert counts.get("cpf") == 1


def test_phone_redacted():
    text, counts = Redactor().redact("Ligue 11 98765-4321 agora")
    assert "98765-4321" not in text
    assert "REDACTED_PHONE" in text
    assert counts.get("phone") == 1


def test_no_pii_counts_empty():
    text, counts = Redactor().redact("Apenas um texto comum sobre gatos.")
    assert counts == {}
    assert "REDACTED" not in text


def test_multiple_types_counted():
    r = Redactor()
    text = "a@b.com e (21) 99876-5432 e cpf 111.222.333-44"
    _, counts = r.redact(text)
    assert counts == {"email": 1, "phone": 1, "cpf": 1}


def test_has_pii():
    r = Redactor()
    assert r.has_pii("x@y.com") is True
    assert r.has_pii("texto limpo") is False
