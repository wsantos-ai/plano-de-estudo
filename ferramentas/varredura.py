"""Varredura das pastas dos projetos.

Lê as fichas em projetos/*.md (campos slug, nome, pasta, status do frontmatter) e,
para cada projeto com pasta local, mostra o que mudou desde uma data:
commits do git, arquivos alterados e a evidência mais recente de contato.
Compara com a coluna "Último contato" do PAINEL.md e aponta alertas.

Só lê. Não altera nenhum arquivo, nem aqui nem nas pastas dos projetos.

Uso:
    python ferramentas/varredura.py                    # últimos 7 dias
    python ferramentas/varredura.py --desde 2026-11-23 # desde uma data
    python ferramentas/varredura.py --detalhes         # lista commits e arquivos
    python ferramentas/varredura.py --saida rascunho.md

No Windows, se os acentos saírem errados: defina PYTHONIOENCODING=utf-8.
"""

from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PROJETOS = RAIZ / "projetos"
PAINEL = RAIZ / "PAINEL.md"

# Pastas ignoradas na busca por arquivos alterados (ruído, não estudo).
IGNORAR = {
    ".git", "node_modules", "__pycache__", ".venv", "venv", "env",
    ".pytest_cache", ".mypy_cache", "backups", ".obsidian", ".idea", ".vscode",
}
LIMITE_DIAS = 14  # regra 4 do método: ativo ou em manutenção sem contato há mais de 14 dias


def ler_frontmatter(caminho: Path) -> dict[str, str]:
    texto = caminho.read_text(encoding="utf-8")
    if not texto.startswith("---"):
        return {}
    fim = texto.find("\n---", 3)
    campos: dict[str, str] = {}
    for linha in texto[3:fim].splitlines():
        if ":" in linha:
            chave, valor = linha.split(":", 1)
            campos[chave.strip()] = valor.strip()
    return campos


def prioridade(fm: dict[str, str]) -> int:
    """Primeiro número do campo prioridade (ex.: "2 (a partir de ...)" -> 2); sem número vai para o fim."""
    m = re.search(r"\d+", fm.get("prioridade", ""))
    return int(m.group(0)) if m else 999


def ler_painel() -> dict[str, dt.date]:
    """slug -> data da coluna "Último contato" (última célula da linha)."""
    contatos: dict[str, dt.date] = {}
    if not PAINEL.exists():
        return contatos
    for linha in PAINEL.read_text(encoding="utf-8").splitlines():
        m = re.search(r"\(projetos/([\w-]+)\.md\)", linha)
        if not m or not linha.startswith("|"):
            continue
        celulas = [c.strip() for c in linha.strip().strip("|").split("|")]
        d = re.search(r"\d{4}-\d{2}-\d{2}", celulas[-1]) if celulas else None
        if d:
            contatos[m.group(1)] = dt.date.fromisoformat(d.group(0))
    return contatos


def git(pasta: Path, *args: str) -> str:
    try:
        r = subprocess.run(
            ["git", "-C", str(pasta), *args],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30,
        )
        return r.stdout.strip() if r.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        return ""


def arquivos_alterados(pasta: Path, desde: dt.datetime) -> tuple[list[tuple[dt.datetime, str]], dt.datetime | None]:
    """(arquivos alterados desde a data, modificação mais recente da pasta inteira)."""
    alterados: list[tuple[dt.datetime, str]] = []
    mais_recente: dt.datetime | None = None
    corte = desde.timestamp()
    for raiz, dirs, nomes in os.walk(pasta):
        dirs[:] = [d for d in dirs if d not in IGNORAR]
        for nome in nomes:
            p = Path(raiz) / nome
            try:
                mtime = p.stat().st_mtime
            except OSError:
                continue
            quando = dt.datetime.fromtimestamp(mtime)
            if mais_recente is None or quando > mais_recente:
                mais_recente = quando
            if mtime >= corte:
                alterados.append((quando, str(p.relative_to(pasta))))
    alterados.sort()
    return alterados, mais_recente


def varrer(desde: dt.date, hoje: dt.date, detalhes: bool) -> str:
    contatos = ler_painel()
    inicio = dt.datetime.combine(desde, dt.time())
    linhas_tabela: list[str] = []
    alertas: list[str] = []
    blocos: list[str] = []

    for ficha, fm in sorted(
        ((f, ler_frontmatter(f)) for f in PROJETOS.glob("*.md")), key=lambda par: prioridade(par[1])
    ):
        slug = fm.get("slug", ficha.stem)
        nome = fm.get("nome", slug)
        status = fm.get("status", "?")
        pasta_txt = fm.get("pasta", "")
        painel = contatos.get(slug)
        pasta = Path(pasta_txt) if re.match(r"^[A-Za-z]:\\", pasta_txt) else None

        if pasta is None or not pasta.is_dir():
            motivo = "sem pasta local" if pasta is None else "pasta não encontrada"
            ultimo = painel
            dias = (hoje - ultimo).days if ultimo else None
            linhas_tabela.append(
                f"| {nome} | {status} | {painel or '—'} | {motivo} | — | — | {dias if dias is not None else '—'} |"
            )
            if pasta is None:
                alertas.append(f"**{nome}:** {motivo}. Só o informe do usuário serve de evidência.")
            else:
                alertas.append(f"**{nome}:** a pasta `{pasta_txt}` não existe.")
            continue

        eh_git = (pasta / ".git").exists()
        commits: list[str] = []
        ultimo_commit: dt.date | None = None
        if eh_git:
            saida = git(pasta, "log", f"--since={desde.isoformat()}", "--format=%cs %s")
            commits = [c for c in saida.splitlines() if c]
            uc = git(pasta, "log", "-1", "--format=%cs")
            ultimo_commit = dt.date.fromisoformat(uc) if uc else None

        alterados, mais_recente = arquivos_alterados(pasta, inicio)
        candidatos = [d for d in (ultimo_commit, mais_recente.date() if mais_recente else None) if d]
        evidencia = max(candidatos) if candidatos else None
        ultimo = max([d for d in (painel, evidencia) if d], default=None)
        dias = (hoje - ultimo).days if ultimo else None

        linhas_tabela.append(
            f"| {nome} | {status} | {painel or '—'} | {evidencia or '—'} | "
            f"{len(commits) if eh_git else 'sem git'} | {len(alterados)} | {dias if dias is not None else '—'} |"
        )

        if status == "ativo" and dias is not None and dias > LIMITE_DIAS:
            alertas.append(f"**{nome}:** {dias} dias sem contato (limite: {LIMITE_DIAS}).")
        if status == "hibernando" and (commits or alterados):
            alertas.append(f"**{nome}:** atividade na pasta durante a hibernação ({len(commits)} commits, {len(alterados)} arquivos).")
        if painel and evidencia and evidencia > painel:
            alertas.append(f"**{nome}:** a pasta tem evidência de {evidencia}, mais nova que o PAINEL ({painel}). Atualizar o PAINEL.")

        if detalhes and (commits or alterados):
            partes = [f"### {nome} (`{pasta}`)"]
            if commits:
                partes.append("Commits:")
                partes += [f"- {c}" for c in commits[:20]]
                if len(commits) > 20:
                    partes.append(f"- … e mais {len(commits) - 20}")
            if alterados:
                partes.append("Arquivos alterados:")
                partes += [f"- {q:%Y-%m-%d %H:%M} · `{a}`" for q, a in alterados[:40]]
                if len(alterados) > 40:
                    partes.append(f"- … e mais {len(alterados) - 40}")
            blocos.append("\n".join(partes))

    saida = [
        f"# Varredura dos projetos — {hoje.isoformat()}",
        "",
        f"Período: desde {desde.isoformat()}. \"Evidência\" é a data mais recente entre o último commit e o arquivo modificado por último na pasta. \"Dias\" conta a partir da data mais nova entre o PAINEL e a evidência.",
        "",
        "| Projeto | Status | PAINEL | Evidência na pasta | Commits | Arquivos alterados | Dias |",
        "|---|---|---|---|---|---|---|",
        *linhas_tabela,
        "",
        "## Alertas",
        *([f"- {a}" for a in alertas] or ["- Nenhum."]),
    ]
    if detalhes:
        saida += ["", "## Detalhes", "", *(blocos or ["Nenhuma atividade no período."])]
    return "\n".join(saida) + "\n"


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Varredura das pastas dos projetos (só leitura).")
    ap.add_argument("--desde", type=dt.date.fromisoformat, help="data inicial AAAA-MM-DD (padrão: 7 dias atrás)")
    ap.add_argument("--detalhes", action="store_true", help="lista commits e arquivos de cada projeto")
    ap.add_argument("--saida", type=Path, help="grava o relatório num arquivo em vez de imprimir")
    args = ap.parse_args()

    hoje = dt.date.today()
    desde = args.desde or hoje - dt.timedelta(days=7)
    relatorio = varrer(desde, hoje, args.detalhes)
    if args.saida:
        args.saida.write_text(relatorio, encoding="utf-8")
        print(f"Relatório gravado em {args.saida}")
    else:
        print(relatorio, end="")


if __name__ == "__main__":
    main()
