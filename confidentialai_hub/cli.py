"""CLI do confidentialai_hub: redact."""

from __future__ import annotations

import argparse
import sys

from .redactor import Redactor


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ConfidentialAI-Hub",
        description="Mascara e-mails, telefones e CPF em texto (redactor de PII).",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("redact", help="Mascara PII em um texto.")
    p.add_argument("--text", "-t", default=None, help="Texto a mascarar.")
    p.add_argument(
        "--output", "-o", default=None,
        help="Arquivo de saída (stdout se omitido).",
    )
    p.add_argument(
        "--quiet", "-q", action="store_true",
        help="Imprime apenas o texto mascarado, sem o resumo.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.cmd == "redact":
        text = args.text if args.text is not None else sys.stdin.read()
        redacted, counts = Redactor().redact(text)

        if args.output:
            with open(args.output, "w", encoding="utf-8") as fh:
                fh.write(redacted)
            target = args.output
        else:
            target = "stdout"

        if args.quiet:
            print(redacted)
        else:
            print(redacted)
            total = sum(counts.values())
            if counts:
                parts = [
                    f"{label}={n}" for label, n in counts.items()
                ]
                print(f"\n[redacted] {total} ocorrência(s): " + ", ".join(parts))
            else:
                print("\n[redacted] nenhuma PII encontrada")
            print(f"[saída] {target}")
        return 0

    parser.error("subcomando desconhecido")
    return 2


if __name__ == "__main__":
    sys.exit(main())
