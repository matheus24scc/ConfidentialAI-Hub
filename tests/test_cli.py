"""Testes da CLI do confidentialai_hub."""

from confidentialai_hub.cli import main


def test_redact_masks_and_reports(capsys):
    rc = main(["redact", "--text", "joana@exemplo.com fone 1198765-4321"])
    out = capsys.readouterr().out
    assert rc == 0
    assert "REDACTED_EMAIL" in out
    assert "REDACTED_PHONE" in out
    assert "2 ocorrência(s)" in out


def test_redact_quiet(capsys):
    rc = main(["redact", "--text", "cpf 123.456.789-00", "--quiet"])
    out = capsys.readouterr().out
    assert rc == 0
    assert "REDACTED_CPF" in out
    assert "ocorrencia" not in out.lower()


def test_redact_no_pii(capsys):
    rc = main(["redact", "--text", "texto sem dados"])
    out = capsys.readouterr().out
    assert rc == 0
    assert "nenhuma PII encontrada" in out
