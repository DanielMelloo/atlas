#!/usr/bin/env python3
"""Gera atlas/references/atlas/*.md a partir de docs/ATLAS_DE_CIBERSEGURANCA.md.

O arquivo completo em docs/ é a fonte única. Edite só ele e rode:
    python3 ferramentas/dividir_atlas.py
"""
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FONTE = RAIZ / "docs" / "ATLAS_DE_CIBERSEGURANCA.md"
DESTINO = RAIZ / "atlas" / "references" / "atlas"

# Seções de nível 2 agrupadas por arquivo, na ordem do atlas.
GRUPOS = [
    ("00-inicio.md", "Início, como usar e mapa do sistema", ["Como usar", "Mapa do sistema"]),
    ("01-publicacao.md", "Bloqueios de publicação e 30 itens de segurança", ["Bloqueios de publicação", "30 itens de segurança"]),
    ("02-ia-no-desenvolvimento.md", "Uso de IA para programar", ["Desenvolvimento com IA"]),
    ("03-identidade.md", "Cadastro, login, recuperação, sessões, login social e Google", ["Cadastro e login", "Recuperação e alteração de conta", "Sessões e login externo"]),
    ("04-permissoes-banco.md", "Permissões, isolamento entre clientes e banco de dados", ["Permissões e isolamento", "Banco de dados"]),
    ("05-web-api-injecao.md", "Formulários, CORS, cabeçalhos, uploads, SSRF, validação e injeção", ["Web, API e arquivos", "Injeção de código e adulteração de requisições"]),
    ("06-pagamentos.md", "Pagamentos, Pix, cartão, webhooks, estornos e MED", ["Pagamentos"]),
    ("07-infraestrutura.md", "Ambientes, segredos, HTTPS, dependências, CI/CD e histórico Git", ["Infraestrutura e entrega"]),
    ("08-lgpd-legal-fiscal.md", "LGPD, Marco Civil, consumidor, ECA Digital, testes autorizados e nota fiscal", ["Privacidade e LGPD", "Obrigações legais e fiscais no Brasil"]),
    ("09-operacao-alertas.md", "Logs, backups, interruptores, alertas ao dono, bloqueios e frequência", ["Operação e incidentes", "Alertas ao dono e bloqueios", "Frequência sugerida"]),
    ("10-ambientes.md", "Dispositivos, domínio, e-mail, nuvem, servidores, chaves, filas, fornecedores, mobile, IA no produto, dados e continuidade", ["Proteção por ambiente"]),
    ("11-ameacas.md", "Catálogo de ameaças com sinais e respostas", ["Catálogo de ameaças"]),
    ("12-resposta-incidentes.md", "Triagem e procedimentos P01 a P13", ["Resposta a incidentes"]),
    ("13-testes.md", "Testes de aceitação T01 a T56", ["Testes de aceitação"]),
    ("14-revisao-relatorio.md", "Revisão completa, modelo de relatório e registro da versão", ["Revisão de segurança e relatório", "Registro da versão"]),
    ("15-referencias.md", "Mapa OWASP, glossário, referências e histórico", ["Mapa OWASP", "Glossário", "Referências", "Histórico de versões"]),
]


def ancora(titulo: str) -> str:
    t = titulo.strip().lower()
    t = re.sub(r"[^\w\- ]", "", t)
    return t.replace(" ", "-")


def main() -> int:
    texto = FONTE.read_text(encoding="utf-8")
    linhas = texto.splitlines(keepends=True)

    # Separa o preâmbulo e cada seção "## ".
    blocos = []  # (titulo, linhas)
    atual_titulo, atual = None, []
    for linha in linhas:
        if linha.startswith("## "):
            blocos.append((atual_titulo, atual))
            atual_titulo, atual = linha[3:].strip(), [linha]
        else:
            atual.append(linha)
    blocos.append((atual_titulo, atual))

    preambulo = blocos[0][1]
    secoes = {t: l for t, l in blocos[1:]}

    conhecidas = {t for _, _, ts in GRUPOS for t in ts}
    faltando = set(secoes) - conhecidas
    sobrando = conhecidas - set(secoes)
    if faltando or sobrando:
        print("Seções sem grupo:", sorted(faltando), "| Grupos sem seção:", sorted(sobrando))
        return 1

    conteudo = {}
    for arquivo, _, titulos in GRUPOS:
        partes = list(preambulo) if arquivo == "00-inicio.md" else []
        for t in titulos:
            partes += secoes[t]
        conteudo[arquivo] = "".join(partes)

    # Mapeia cada âncora para o arquivo onde está.
    onde = {}
    for arquivo, texto_arq in conteudo.items():
        for h in re.findall(r"^#+ (.+)$", texto_arq, re.M):
            onde.setdefault(ancora(h), arquivo)

    def ajustar(arquivo, texto_arq):
        def troca(m):
            alvo = m.group(1)
            dono = onde.get(alvo)
            if dono is None:
                raise SystemExit(f"Âncora inexistente: #{alvo}")
            return f"]({dono}#{alvo})" if dono != arquivo else m.group(0)
        return re.sub(r"\]\(#([^)]+)\)", troca, texto_arq)

    DESTINO.mkdir(parents=True, exist_ok=True)
    for antigo in DESTINO.glob("*.md"):
        antigo.unlink()

    aviso = "<!-- Gerado por ferramentas/dividir_atlas.py a partir de docs/ATLAS_DE_CIBERSEGURANCA.md. Não edite aqui. -->\n\n"
    indice = [aviso, "# Índice do atlas\n\n",
              "Leia só os arquivos que a tarefa toca. Regras usam IDs como **PAG-05**, testes vão de T01 a T56 e procedimentos de P01 a P13.\n\n",
              "| Arquivo | Conteúdo | Regras | Testes e procedimentos |\n| --- | --- | --- | --- |\n"]
    for arquivo, descricao, _ in GRUPOS:
        final = ajustar(arquivo, conteudo[arquivo])
        (DESTINO / arquivo).write_text(aviso + final, encoding="utf-8")
        regras = sorted(set(re.findall(r"^\*\*([A-Z]+-\d+)", final, re.M)),
                        key=lambda r: (r.split("-")[0], int(r.split("-")[1])))
        prefixos = {}
        for r in regras:
            p, n = r.split("-")
            prefixos.setdefault(p, []).append(n)
        txt_regras = ", ".join(f"{p}-{ns[0]}" + (f" a {p}-{ns[-1]}" if len(ns) > 1 else "") for p, ns in prefixos.items()) or "—"
        tests = re.findall(r"^\| (T\d\d) \|", final, re.M)
        procs = re.findall(r"^### (P\d\d)", final, re.M)
        extra = []
        if tests:
            extra.append(f"{tests[0]} a {tests[-1]}")
        if procs:
            extra.append(f"{procs[0]} a {procs[-1]}")
        indice.append(f"| [{arquivo}]({arquivo}) | {descricao} | {txt_regras} | {' · '.join(extra) or '—'} |\n")
    (DESTINO / "INDICE.md").write_text("".join(indice), encoding="utf-8")
    print(f"{len(GRUPOS)} arquivos gerados em {DESTINO.relative_to(RAIZ)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
