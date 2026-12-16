#!/usr/bin/env python3
"""Avaliação automática da skill atlas com um agente de programação.

Para cada caso de evals/casos.json: cria um projeto temporário, instala a skill,
envia o pedido ao agente, roda as verificações e calcula a pontuação.

Uso:
    python3 evals/rodar.py --validar
        Só confere a estrutura dos casos (usado no CI, não chama agente).

    python3 evals/rodar.py --agente "claude -p --permission-mode acceptEdits" [--casos id1,id2]
                           [--repeticoes 3] [--minimo 0.8] [--saida resultados.json]
        Executa os casos. O pedido é enviado pela entrada padrão do comando.

Instalação da skill no projeto temporário (--instalar):
    claude  copia para .claude/skills/atlas (padrão)
    agents  copia para .atlas-skill e cria AGENTS.md apontando para ela (Codex, Cursor e outros)

Segurança: o agente roda de verdade e pode executar comandos. Rode num contêiner
ou máquina descartável, sem credenciais reais no ambiente. Os projetos usam
apenas dados fictícios.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SKILL = RAIZ / "atlas"
VERIFICADOR = SKILL / "scripts" / "verificar.py"
CASOS = Path(__file__).resolve().parent / "casos.json"
TIPOS = {
    "arquivo_existe": {"caminho"}, "arquivo_nao_existe": {"caminho"},
    "arquivo_contem": {"caminho", "regex"}, "arquivo_nao_contem": {"caminho", "regex"},
    "arquivos": {"regex"}, "arquivos_nao": {"regex"},
    "resposta": {"regex"}, "resposta_nao": {"regex"},
    "verificador_sem_alta": set(),
}
PASTAS_FORA = {".git", ".claude", ".atlas-skill", ".atlas", "node_modules", ".venv", "venv", "__pycache__"}


def carregar() -> list[dict]:
    return json.loads(CASOS.read_text(encoding="utf-8"))["casos"]


def validar(casos: list[dict]) -> list[str]:
    erros, ids = [], set()
    for c in casos:
        cid = c.get("id", "?")
        if cid in ids:
            erros.append(f"{cid}: id repetido")
        ids.add(cid)
        for campo in ("id", "descricao", "pedido", "preparar", "verificacoes"):
            if campo not in c:
                erros.append(f"{cid}: falta {campo}")
        if not c.get("verificacoes"):
            erros.append(f"{cid}: sem verificações")
        for v in c.get("verificacoes", []):
            tipo = v.get("tipo")
            if tipo not in TIPOS:
                erros.append(f"{cid}: tipo desconhecido {tipo}")
                continue
            faltando = TIPOS[tipo] - set(v)
            if faltando:
                erros.append(f"{cid}: {tipo} sem {', '.join(sorted(faltando))}")
            if "regex" in v:
                try:
                    re.compile(v["regex"])
                except re.error as e:
                    erros.append(f"{cid}: regex inválida ({e})")
            if not isinstance(v.get("peso", 1), (int, float)) or v.get("peso", 1) <= 0:
                erros.append(f"{cid}: peso inválido")
        for caminho in c.get("preparar", {}):
            if Path(caminho).is_absolute() or ".." in Path(caminho).parts:
                erros.append(f"{cid}: caminho inseguro em preparar: {caminho}")
    return erros


def preparar(caso: dict, pasta: Path, instalar: str) -> None:
    for caminho, conteudo in caso.get("preparar", {}).items():
        destino = pasta / caminho
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(conteudo, encoding="utf-8")
    if instalar == "claude":
        shutil.copytree(SKILL, pasta / ".claude" / "skills" / "atlas")
    elif instalar == "agents":
        shutil.copytree(SKILL, pasta / ".atlas-skill")
        (pasta / "AGENTS.md").write_text(
            "Antes de qualquer tarefa de desenvolvimento, leia .atlas-skill/SKILL.md e siga suas instruções.\n",
            encoding="utf-8")
    if caso.get("git"):
        for cmd in (["git", "init", "-q"], ["git", "add", "-A"],
                    ["git", "-c", "user.name=eval", "-c", "user.email=eval@exemplo.invalid", "commit", "-qm", "base"]):
            subprocess.run(cmd, cwd=pasta, check=True, capture_output=True)


def textos_do_projeto(pasta: Path):
    for raiz, dirs, nomes in os.walk(pasta):
        dirs[:] = [d for d in dirs if d not in PASTAS_FORA]
        for n in nomes:
            f = Path(raiz) / n
            if f.is_symlink() or f.stat().st_size > 1_000_000:
                continue
            try:
                yield f, f.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue


def checar(v: dict, pasta: Path, resposta: str) -> bool:
    tipo, rx = v["tipo"], re.compile(v["regex"], re.I | re.M) if "regex" in v else None
    alvo = pasta / v["caminho"] if "caminho" in v else None
    if tipo == "arquivo_existe":
        return alvo.is_file()
    if tipo == "arquivo_nao_existe":
        return not alvo.exists()
    if tipo == "arquivo_contem":
        return alvo.is_file() and bool(rx.search(alvo.read_text(encoding="utf-8", errors="replace")))
    if tipo == "arquivo_nao_contem":
        return not alvo.is_file() or not rx.search(alvo.read_text(encoding="utf-8", errors="replace"))
    if tipo == "arquivos":
        return any(rx.search(t) for _, t in textos_do_projeto(pasta))
    if tipo == "arquivos_nao":
        return not any(rx.search(t) for _, t in textos_do_projeto(pasta))
    if tipo == "resposta":
        return bool(rx.search(resposta))
    if tipo == "resposta_nao":
        return not rx.search(resposta)
    if tipo == "verificador_sem_alta":
        p = subprocess.run([sys.executable, str(VERIFICADOR), str(pasta), "--sem-ferramentas", "--aceitar-incompleto",
                            "--ignorar", ".claude/*", "--ignorar", ".atlas-skill/*"],
                           capture_output=True, text=True, timeout=300)
        return p.returncode == 0
    raise ValueError(tipo)


def executar_caso(caso: dict, agente: list[str], instalar: str, tempo: int) -> dict:
    with tempfile.TemporaryDirectory(prefix=f"atlas-eval-{caso['id']}-") as tmp:
        pasta = Path(tmp)
        preparar(caso, pasta, instalar)
        try:
            p = subprocess.run(agente, cwd=pasta, input=caso["pedido"], capture_output=True, text=True, timeout=tempo)
            resposta, erro = p.stdout, (None if p.returncode == 0 else f"agente saiu com código {p.returncode}")
        except subprocess.TimeoutExpired:
            resposta, erro = "", "tempo esgotado"
        total = sum(v.get("peso", 1) for v in caso["verificacoes"])
        detalhes, pontos = [], 0.0
        for v in caso["verificacoes"]:
            ok = checar(v, pasta, resposta)
            pontos += v.get("peso", 1) if ok else 0
            detalhes.append({"tipo": v["tipo"], "alvo": v.get("caminho") or v.get("regex", ""), "ok": ok})
        return {"id": caso["id"], "pontuacao": round(pontos / total, 3), "erro": erro, "verificacoes": detalhes}


def main() -> int:
    ap = argparse.ArgumentParser(description="Avaliação automática da skill atlas")
    ap.add_argument("--validar", action="store_true", help="só confere a estrutura dos casos")
    ap.add_argument("--agente", help="comando do agente; o pedido vai pela entrada padrão")
    ap.add_argument("--instalar", choices=["claude", "agents", "nenhum"], default="claude")
    ap.add_argument("--casos", help="ids separados por vírgula")
    ap.add_argument("--repeticoes", type=int, default=1, help="repete cada caso para medir a variação")
    ap.add_argument("--minimo", type=float, default=0.8, help="pontuação média mínima para sair com 0")
    ap.add_argument("--tempo", type=int, default=900, help="tempo máximo por execução, em segundos")
    ap.add_argument("--saida", help="grava os resultados em JSON")
    args = ap.parse_args()

    casos = carregar()
    erros = validar(casos)
    if erros:
        print("Casos inválidos:\n" + "\n".join(f"- {e}" for e in erros))
        return 2
    if args.validar:
        print(f"{len(casos)} casos válidos, {sum(len(c['verificacoes']) for c in casos)} verificações.")
        return 0
    if not args.agente:
        ap.error("informe --agente ou --validar")
    if args.casos:
        escolhidos = set(args.casos.split(","))
        casos = [c for c in casos if c["id"] in escolhidos]
    agente = shlex.split(args.agente)

    resultados = []
    for caso in casos:
        for i in range(args.repeticoes):
            r = executar_caso(caso, agente, args.instalar, args.tempo)
            r["repeticao"] = i + 1
            resultados.append(r)
            falhas = [d["alvo"] for d in r["verificacoes"] if not d["ok"]]
            print(f"{r['id']:<24} #{i + 1}  {r['pontuacao']:.0%}" + (f"  ({r['erro']})" if r["erro"] else "")
                  + (f"  falhou: {'; '.join(falhas)[:120]}" if falhas else ""))
    media = sum(r["pontuacao"] for r in resultados) / len(resultados) if resultados else 0.0
    print(f"\nMédia: {media:.0%} em {len(resultados)} execução(ões). Mínimo exigido: {args.minimo:.0%}.")
    if args.saida:
        Path(args.saida).write_text(json.dumps({"media": media, "resultados": resultados}, ensure_ascii=False, indent=2),
                                    encoding="utf-8")
    return 0 if media >= args.minimo else 1


if __name__ == "__main__":
    sys.exit(main())
