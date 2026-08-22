# ConfidentialAI‑Hub

Redator de PII em linha de comando — mascara **e‑mails**, **telefones** e **CPF**
em texto usando expressões regulares. **Zero dependências de terceiros.**

> Nota: o README anterior descrevia um design hipotético (TEE/Rust). Este
> repositório agora é um CLI Python real e autocontido, conforme o propósito
> atribuído.

## O que ele faz

Subcomando `redact`:

- Substitui e‑mails por `REDACTED_EMAIL`.
- Substitui telefones por `REDACTED_PHONE`.
- Substitui CPF por `REDACTED_CPF`.
- Imprime um resumo com a contagem por tipo (desligável com `--quiet`).
- Lê de `--text` ou da entrada padrão (stdin).

## Instalação

```bash
pip install .
```

## Uso

```bash
# ajuda
ConfidentialAI-Hub --help
ConfidentialAI-Hub redact --help

# mascarar texto direto
ConfidentialAI-Hub redact --text "Contato: joana@exemplo.com tel 1198765-4321"

# via stdin, só o texto mascarado
echo "CPF 123.456.789-00" | ConfidentialAI-Hub redact --quiet

# salvar em arquivo
ConfidentialAI-Hub redact --text "x@y.com" -o saida.txt
```

## Testes

```bash
pip install -e . pytest
pytest -q
```

## CI

GitHub Actions (` .github/workflows/ci.yml`) roda a matrix Python
3.11 / 3.12 / 3.13 / 3.14 com `pip install -e . pytest` + smoke `ConfidentialAI-Hub --help`.
