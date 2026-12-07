"""Roda as consultas de sql/analises e salva os resultados em docs/analises.md.

Uso: python -m src.analises
"""

import logging
from pathlib import Path

from src.config import BASE_DIR
from src.load import criar_cliente

log = logging.getLogger("analises")

SQL_DIR = BASE_DIR / "sql" / "analises"
SAIDA = BASE_DIR / "docs" / "analises.md"


def cabecalho(sql: str) -> str:
    """Junta as linhas de comentário do início do arquivo (a pergunta de negócio)."""
    linhas = []
    for linha in sql.splitlines():
        if not linha.startswith("--"):
            break
        linhas.append(linha[2:].strip())
    return " ".join(linhas)


def tabela_markdown(linhas: list[dict]) -> str:
    if not linhas:
        return "_Sem linhas._"
    colunas = list(linhas[0].keys())
    texto = lambda v: "–" if v is None else str(v).replace("|", "\\|")
    saida = ["| " + " | ".join(colunas) + " |", "|" + "|".join(["---"] * len(colunas)) + "|"]
    for linha in linhas:
        saida.append("| " + " | ".join(texto(linha[c]) for c in colunas) + " |")
    return "\n".join(saida)


def rodar(client) -> str:
    partes = ["# Análises\n\nGerado por `python -m src.analises`.\n"]
    for arquivo in sorted(SQL_DIR.glob("*.sql")):
        sql = arquivo.read_text(encoding="utf-8")
        linhas = [dict(l.items()) for l in client.query(sql).result()]
        log.info("%s: %d linhas", arquivo.stem, len(linhas))
        partes.append(f"## {arquivo.stem}\n\n{cabecalho(sql)}\n\n{tabela_markdown(linhas)}\n")
    return "\n".join(partes)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    texto = rodar(criar_cliente())
    SAIDA.parent.mkdir(exist_ok=True)
    SAIDA.write_text(texto, encoding="utf-8")
    print(texto)


if __name__ == "__main__":
    main()
