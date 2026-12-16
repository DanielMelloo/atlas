#!/usr/bin/env python3
"""Verificação mecânica de segurança do Atlas.

Procura no projeto problemas que podem ser detectados por padrão de texto:
segredos, variáveis públicas sensíveis, SQL montado com texto, TLS desligado,
CORS aberto, regras de banco abertas, portas expostas e outros. Também roda
gitleaks, npm audit e pip-audit quando estiverem instalados.

Uso:
    python3 verificar.py [pasta_do_projeto] [--saida relatorio.md] [--sem-ferramentas]

Só usa a biblioteca padrão. Valores de segredos nunca são impressos.
Código de saída: 1 se houver achado ALTA, 0 caso contrário.

Segurança do próprio verificador: arquivos que são links simbólicos são ignorados,
valores parecidos com segredos são mascarados no relatório e o git roda sem
fsmonitor nem hooks. Mesmo assim, gitleaks, npm e pip-audit leem configurações do
projeto. Para pastas baixadas de terceiros, que não vieram de um clone, use
--sem-ferramentas ou rode dentro de um contêiner descartável.

Um achado é um indício para revisão, não uma prova. Ausência de achados
não prova que o projeto é seguro: as regras de autorização, pagamento e
lógica de negócio exigem revisão e testes (veja o atlas).
"""
from __future__ import annotations

import argparse
import base64
import fnmatch
import json
import os
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

PASTAS_IGNORADAS = {
    ".git", "node_modules", ".next", ".nuxt", "dist", "build", "out", ".venv", "venv",
    "env", "__pycache__", ".mypy_cache", ".pytest_cache", "coverage", ".turbo", ".expo",
    "Pods", ".gradle", "vendor", "target", ".svelte-kit", ".vercel", ".cache",
}
ARQUIVOS_IGNORADOS = ["ATLAS_DE_CIBERSEGURANCA*.md", "*.min.js", "*.map", "*.lock",
                      "package-lock.json", "pnpm-lock.yaml", "yarn.lock", "poetry.lock"]
EXTENSOES_TEXTO = {
    ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".vue", ".svelte", ".py", ".rb", ".php",
    ".go", ".java", ".kt", ".cs", ".json", ".yml", ".yaml", ".toml", ".ini", ".cfg", ".conf",
    ".env", ".sql", ".rules", ".html", ".htm", ".sh", ".tf", ".properties", ".xml", ".md",
    ".txt", ".dockerfile",
}
NOMES_TEXTO = {"Dockerfile", ".env", "Procfile", "firestore.rules", "storage.rules", "database.rules.json"}
TAMANHO_MAX = 1_000_000


@dataclass
class Achado:
    gravidade: str  # ALTA, MEDIA, BAIXA
    regra: str
    titulo: str
    arquivo: str
    linha: int
    trecho: str
    orientacao: str


ORDEM = {"ALTA": 0, "MEDIA": 1, "BAIXA": 2}

# (gravidade, regra, título, regex, orientação, é_segredo)
SEGREDOS = [
    ("ALTA", "INF-02", "Chave privada no código", r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----",
     "Retire do repositório, guarde no cofre e substitua a chave (P03)."),
    ("ALTA", "INF-02", "Chave de acesso AWS", r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b",
     "Revogue no IAM, substitua e investigue o uso (P03)."),
    ("ALTA", "INF-02", "Token do GitHub", r"\b(?:ghp|gho|ghu|ghs|ghr|github_pat)_[A-Za-z0-9_]{20,}\b",
     "Revogue no GitHub e substitua (P03)."),
    ("ALTA", "INF-02", "Chave secreta da Stripe", r"\b(?:sk|rk)_live_[A-Za-z0-9]{16,}\b",
     "Revogue no painel da Stripe e substitua (P03)."),
    ("MEDIA", "INF-02", "Chave secreta de teste da Stripe", r"\bsk_test_[A-Za-z0-9]{16,}\b",
     "Mesmo de teste, mova para variável de ambiente fora do repositório."),
    ("MEDIA", "INF-02", "Chave de API do Google", r"\bAIza[0-9A-Za-z_\-]{35}\b",
     "Se for chave de navegador, restrinja por domínio e API no console. Se for de servidor, mova para o cofre."),
    ("ALTA", "INF-02", "Token do Slack", r"\bxox[abprs]-[A-Za-z0-9-]{10,}\b", "Revogue e substitua (P03)."),
    ("ALTA", "INF-02", "Chave da OpenAI ou Anthropic", r"\b(?:sk-proj-|sk-ant-)[A-Za-z0-9_\-]{20,}\b",
     "Revogue no painel do provedor e substitua (P03)."),
    ("ALTA", "INF-02", "URL de banco com senha", r"\b(?:postgres(?:ql)?|mysql|mongodb(?:\+srv)?|redis|amqp)://[^\s:/@'\"]+:[^\s@'\"]{3,}@",
     "Mova a URL para variável de ambiente no cofre e troque a senha se já foi versionada."),
]

PADROES = [
    # Variáveis públicas com nome de segredo
    ("ALTA", "INF-02", "Segredo em variável pública do cliente",
     r"\b(?:NEXT_PUBLIC|VITE|EXPO_PUBLIC|REACT_APP|NUXT_PUBLIC|PUBLIC)_[A-Z0-9_]*(?:SECRET|SERVICE_ROLE|PRIVATE|PASSWORD|PASSWD)[A-Z0-9_]*",
     "Tudo com esses prefixos vai para o navegador ou app. Mova a chamada para o servidor."),
    # TLS desligado
    ("ALTA", "IA-03", "Verificação de certificado desligada",
     r"rejectUnauthorized\s*:\s*false|NODE_TLS_REJECT_UNAUTHORIZED\s*=?\s*['\"]?0|verify\s*=\s*False|_create_unverified_context|InsecureSkipVerify\s*:\s*true|CERT_NONE",
     "Corrija a cadeia de certificados em vez de desligar a verificação."),
    # SQL montado com texto
    ("ALTA", "BD-02", "SQL bruto inseguro do ORM", r"\$(?:queryRawUnsafe|executeRawUnsafe)\s*\(",
     "Use $queryRaw com template marcado ou consultas do ORM."),
    ("ALTA", "BD-02", "SQL montado com interpolação",
     r"""(?:execute|executemany|query|raw|sql|run|all|get|prepare)\s*\(\s*`[^`]*\b(?:SELECT|INSERT|UPDATE|DELETE)\b[^`]*\$\{""",
     "Passe valores como parâmetros ($1, ?) ou use o template marcado da biblioteca."),
    ("ALTA", "BD-02", "SQL montado com interpolação",
     r"""(?:execute|executemany|query|raw|prepare)\s*\(\s*["'][^"'\n]*\b(?:SELECT|INSERT|UPDATE|DELETE)\b[^"'\n]*["']\s*(?:\+|%\s*[(\w]|\.format\s*\()""",
     "Passe valores como parâmetros (?, $1, %s com tupla separada)."),
    ("ALTA", "BD-02", "SQL montado com interpolação",
     r"""(?:execute|executemany|query|raw)\s*\(\s*f["'][^"'\n]*\b(?:SELECT|INSERT|UPDATE|DELETE|FROM|WHERE)\b""",
     "Passe valores como parâmetros (?, $1, %s com tupla separada)."),
    # Desserialização e execução
    ("ALTA", "VAL-03", "Desserialização insegura",
     r"\bpickle\.loads?\s*\(|\byaml\.load\s*\((?![^)]*SafeLoader)|\bunserialize\s*\(|node-serialize|\bmarshal\.loads\s*\(",
     "Use JSON com esquema ou yaml.safe_load."),
    ("MEDIA", "VAL-03", "Execução dinâmica de código", r"(?<![\w.])eval\s*\(|new\s+Function\s*\(|(?<![\w.])exec\s*\(",
     "Remova ou garanta que nenhum dado externo chegue aqui."),
    ("MEDIA", "VAL-03", "Comando de sistema com interpretador",
     r"shell\s*=\s*True|os\.system\s*\(|child_process[^\n]*\bexec(?:Sync)?\s*\(|\bexecSync\s*\(\s*`",
     "Use execFile/spawn ou subprocess com lista de argumentos e sem shell."),
    # XSS
    ("MEDIA", "WEB-02", "HTML inserido sem escape",
     r"dangerouslySetInnerHTML|\.innerHTML\s*=|v-html\s*=|\|\s*safe\b|mark_safe\s*\(|\{\{\{|bypassSecurityTrust",
     "Confirme que o conteúdo é fixo ou sanitizado com biblioteca mantida (DOMPurify, bleach)."),
    # CORS
    ("ALTA", "WEB-03", "CORS aberto com credenciais",
     r"origin\s*:\s*(?:true|['\"]\*['\"])[^\n}]*credentials\s*:\s*true|credentials\s*:\s*true[^\n}]*origin\s*:\s*(?:true|['\"]\*['\"])|CORS_ALLOW_CREDENTIALS\s*=\s*True",
     "Use só a origem HTTPS exata de produção."),
    ("MEDIA", "WEB-03", "CORS liberado para qualquer origem",
     r"Access-Control-Allow-Origin['\"]?\s*[,:]\s*['\"]\*|origin\s*:\s*['\"]\*['\"]|CORS_ALLOW_ALL_ORIGINS\s*=\s*True|CORS_ORIGIN_ALLOW_ALL\s*=\s*True|\bcors\s*\(\s*\)|CORS\s*\(\s*app\s*\)",
     "Restrinja à origem exata ou desligue o CORS se site e API têm a mesma origem."),
    # Sessão e tokens
    ("MEDIA", "SES-01", "Token guardado no localStorage",
     r"localStorage\.setItem\s*\(\s*['\"`][^'\"`]*(?:token|jwt|session|auth)[^'\"`]*['\"`]",
     "Prefira cookie HttpOnly emitido pelo servidor."),
    ("MEDIA", "SES-01", "Cookie acessível por script", r"httpOnly\s*:\s*false|SESSION_COOKIE_HTTPONLY\s*=\s*False",
     "Cookies de sessão devem ser HttpOnly."),
    ("MEDIA", "SES-01", "Cookie sem Secure", r"secure\s*:\s*false|SESSION_COOKIE_SECURE\s*=\s*False|CSRF_COOKIE_SECURE\s*=\s*False",
     "Em produção, use Secure. Confirme se isso só vale para desenvolvimento."),
    ("ALTA", "SES-03", "JWT sem verificação de assinatura",
     r"verify_signature['\"]?\s*:\s*False|algorithms\s*=\s*\[\s*['\"]none['\"]|jwt\.decode\s*\([^)]*verify\s*=\s*False|ignoreExpiration\s*:\s*true|algorithms\s*:\s*\[[^\]]*['\"]none['\"]",
     "Verifique assinatura, algoritmo fixo, emissor, público e prazo."),
    # Criptografia
    ("MEDIA", "CRI-01", "Gerador não criptográfico para valor sensível",
     r"Math\.random\s*\(\)[^\n]{0,80}(?:token|code|codigo|otp|senha|password|secret|nonce|salt|id)|(?:token|code|codigo|otp|senha|password|secret|nonce|salt)[^\n]{0,80}Math\.random\s*\(|\brandom\.(?:randint|choice|random)\s*\([^\n]{0,60}(?:token|code|otp|senha|password|secret)|(?:token|code|otp|senha|password|secret)[^\n]{0,60}\brandom\.(?:randint|choice|random)\s*\(",
     "Use crypto.randomBytes/randomUUID ou o módulo secrets."),
    ("ALTA", "AUT-04", "Senha com hash rápido",
     r"(?:md5|sha1|sha256|sha512)[^\n]{0,40}(?:password|senha)|(?:password|senha)[^\n]{0,40}(?:md5|sha1|sha256|sha512)|createHash\s*\(\s*['\"](?:md5|sha1|sha256)['\"]\s*\)\s*\.update\s*\(\s*(?:password|senha)",
     "Use Argon2id (ou bcrypt/scrypt) por biblioteca mantida."),
    # Configuração
    ("MEDIA", "INF-01", "Modo de depuração ligado",
     r"^\s*DEBUG\s*=\s*True\b|app\.run\s*\([^)]*debug\s*=\s*True|FLASK_DEBUG\s*=\s*1|ALLOWED_HOSTS\s*=\s*\[\s*['\"]\*['\"]\s*\]",
     "Garanta que produção leia DEBUG de variável de ambiente, desligado por padrão, e ALLOWED_HOSTS com os nomes reais."),
    ("MEDIA", "WEB-03", "Redirecionamento com destino vindo da requisição",
     r"redirect\s*\(\s*(?:req|request)\.(?:query|args|GET|params|body)|res\.redirect\s*\(\s*req\.(?:query|body|params)",
     "Aceite só caminhos internos ou uma lista fixa de destinos."),
]

PORTAS_SENSIVEIS = {"5432": "PostgreSQL", "3306": "MySQL", "27017": "MongoDB", "6379": "Redis",
                    "9200": "Elasticsearch", "5672": "RabbitMQ", "11211": "Memcached", "1433": "SQL Server",
                    "15672": "RabbitMQ admin", "8081": "painel de banco", "5050": "pgAdmin"}


def ignorado(caminho: Path, raiz: Path, extras: list[str]) -> bool:
    rel = caminho.relative_to(raiz).as_posix()
    if any(p in PASTAS_IGNORADAS for p in caminho.relative_to(raiz).parts[:-1]):
        return True
    if rel == ".atlas/verificar.py":
        return True
    # Só pula o próprio conteúdo do atlas quando a pasta verificada é o repositório da skill.
    if (rel.startswith("atlas/references/") or rel.startswith("atlas/scripts/")) and eh_repo_da_skill(raiz):
        return True
    nome = caminho.name
    return any(fnmatch.fnmatch(nome, g) or fnmatch.fnmatch(rel, g) for g in ARQUIVOS_IGNORADOS + extras)


def eh_repo_da_skill(raiz: Path) -> bool:
    return (raiz / "atlas" / "SKILL.md").is_file() and (raiz / "ferramentas" / "dividir_atlas.py").is_file()


def percorrer(raiz: Path):
    """Arquivos regulares do projeto, sem seguir links simbólicos."""
    for pasta, subpastas, nomes in os.walk(raiz, followlinks=False):
        subpastas[:] = [d for d in subpastas if d not in PASTAS_IGNORADAS]
        for nome in nomes:
            c = Path(pasta) / nome
            if not c.is_symlink() and c.is_file():
                yield c


def procurar(raiz: Path, padrao: str):
    for c in percorrer(raiz):
        if fnmatch.fnmatch(c.name, padrao):
            yield c


def arquivos(raiz: Path, extras: list[str]):
    for c in percorrer(raiz):
        if ignorado(c, raiz, extras):
            continue
        nome = c.name
        if c.suffix.lower() in EXTENSOES_TEXTO or nome in NOMES_TEXTO or nome.startswith(".env"):
            try:
                if c.stat().st_size <= TAMANHO_MAX:
                    yield c
            except OSError:
                continue


def ler(c: Path) -> str | None:
    try:
        dados = c.read_bytes()
    except OSError:
        return None
    if b"\x00" in dados[:4096]:
        return None
    return dados.decode("utf-8", errors="replace")


def mascarar(linha: str, total: bool = False) -> str:
    """Oculta valores que podem ser segredos antes de irem para o relatório."""
    if total:
        linha = re.sub(r"([=:]\s*['\"]?)[^\s'\",;]+", r"\1***", linha)
    def parece_segredo(t: str) -> bool:
        # Nomes como NEXT_PUBLIC_SUPABASE_URL ficam visíveis; valores aleatórios não.
        tem_digito = any(ch.isdigit() for ch in t)
        mistura = any(ch.islower() for ch in t) and any(ch.isupper() for ch in t) and "_" not in t
        return tem_digito or mistura

    return re.sub(r"[A-Za-z0-9+/_\-]{20,}",
                  lambda m: m.group(0)[:4] + "***" if parece_segredo(m.group(0)) else m.group(0), linha)


def resumo(linha: str, total: bool = False) -> str:
    linha = mascarar(linha.strip(), total)
    return (linha[:157] + "...") if len(linha) > 160 else linha


def eh_service_role_jwt(texto: str) -> list[int]:
    linhas = []
    for m in re.finditer(r"eyJ[A-Za-z0-9_-]{10,}\.(eyJ[A-Za-z0-9_-]{10,})\.[A-Za-z0-9_-]{10,}", texto):
        corpo = m.group(1) + "=" * (-len(m.group(1)) % 4)
        try:
            dados = json.loads(base64.urlsafe_b64decode(corpo))
        except Exception:
            continue
        if isinstance(dados, dict) and dados.get("role") == "service_role":
            linhas.append(texto.count("\n", 0, m.start()) + 1)
    return linhas


def verificar_conteudo(raiz: Path, extras: list[str]) -> list[Achado]:
    achados: list[Achado] = []
    compilados_seg = [(g, r, t, re.compile(p), o) for g, r, t, p, o in SEGREDOS]
    compilados = [(g, r, t, re.compile(p, re.M | (0 if r in {"INF-02", "INF-01"} else re.I)), o)
                  for g, r, t, p, o in PADROES]
    for c in arquivos(raiz, extras):
        texto = ler(c)
        if texto is None:
            continue
        rel = c.relative_to(raiz).as_posix()
        exemplo = re.search(r"\.(example|sample|template|dist)$|example", c.name, re.I) is not None
        linhas = texto.splitlines()
        for g, r, t, rx, o in compilados_seg:
            for m in rx.finditer(texto):
                n = texto.count("\n", 0, m.start()) + 1
                grav = "BAIXA" if exemplo else g
                achados.append(Achado(grav, r, t, rel, n, "[valor oculto]", o))
        for n in eh_service_role_jwt(texto):
            achados.append(Achado("ALTA", "BD-04", "Chave service_role do Supabase", rel, n, "[valor oculto]",
                                  "Essa chave ignora RLS. Só pode existir no servidor e no cofre. Se foi versionada, gere outra (P03)."))
        if c.suffix.lower() == ".md":
            continue
        for g, r, t, rx, o in compilados:
            for m in rx.finditer(texto):
                n = texto.count("\n", 0, m.start()) + 1
                linha = linhas[n - 1] if n - 1 < len(linhas) else ""
                if linha.lstrip().startswith(("#", "//", "*", "--")) and r != "INF-02":
                    continue
                achados.append(Achado(g, r, t, rel, n, resumo(linha, total=(r == "INF-02")), o))
    return achados


def verificar_estrutura(raiz: Path) -> list[Achado]:
    achados: list[Achado] = []
    git = shutil.which("git") and (raiz / ".git").exists()

    # .env versionado
    if git:
        try:
            rastreados = subprocess.run(["git", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null", "-C", str(raiz), "ls-files"], capture_output=True, text=True, timeout=60).stdout.splitlines()
        except Exception:
            rastreados = []
        for f in rastreados:
            nome = Path(f).name
            if (nome.startswith(".env") and not re.search(r"example|sample|template|dist", nome, re.I)) or \
               re.search(r"\.(pem|key|p12|pfx|jks|keystore)$|id_rsa|service-account.*\.json|credentials\.json|\.sqlite3?$|\.db$|dump\.sql|backup", nome, re.I):
                achados.append(Achado("ALTA", "INF-06", "Arquivo sensível versionado no Git", f, 0, "",
                                      "Remova do repositório, adicione ao .gitignore e trate o conteúdo como exposto (INF-07, P03)."))
    gi = raiz / ".gitignore"
    if (raiz / "package.json").exists() or (raiz / "requirements.txt").exists() or (raiz / "pyproject.toml").exists():
        if not gi.exists() or ".env" not in gi.read_text(encoding="utf-8", errors="replace"):
            achados.append(Achado("MEDIA", "INF-06", ".gitignore não exclui .env", ".gitignore", 0, "",
                                  "Inclua .env e .env.* (mantendo .env.example)."))

    # Lockfile
    if (raiz / "package.json").exists() and not any((raiz / l).exists() for l in ["package-lock.json", "pnpm-lock.yaml", "yarn.lock", "bun.lockb", "bun.lock"]):
        achados.append(Achado("MEDIA", "INF-04", "Projeto Node sem lockfile", "package.json", 0, "",
                              "Versione o lockfile e use instalação reproduzível (npm ci)."))
    if (raiz / "requirements.txt").exists():
        req = (raiz / "requirements.txt").read_text(encoding="utf-8", errors="replace")
        soltas = [l for l in req.splitlines() if l.strip() and not l.startswith(("#", "-")) and "==" not in l]
        if soltas:
            achados.append(Achado("BAIXA", "INF-04", "Dependências Python sem versão fixa", "requirements.txt", 0,
                                  f"{len(soltas)} linha(s) sem ==", "Fixe versões (pip-tools, uv ou poetry com lock)."))

    # Scripts de instalação e ações sem hash
    for wf in [w for w in procurar(raiz, "*.y*ml") if w.parent == raiz / ".github" / "workflows"]:
        txt = wf.read_text(encoding="utf-8", errors="replace")
        for i, l in enumerate(txt.splitlines(), 1):
            m = re.search(r"uses:\s*([\w.-]+/[\w./-]+)@([\w.-]+)", l)
            if m and not re.fullmatch(r"[0-9a-f]{40}", m.group(2)) and not m.group(1).startswith(("actions/", "github/")):
                achados.append(Achado("BAIXA", "INF-04", "Ação de CI de terceiro sem hash fixo", wf.relative_to(raiz).as_posix(), i,
                                      resumo(l), "Fixe pelo hash completo do commit."))
            if re.search(r"pull_request_target", l):
                achados.append(Achado("MEDIA", "INF-05", "Workflow com pull_request_target", wf.relative_to(raiz).as_posix(), i,
                                      resumo(l), "Não faça checkout nem rode código do PR com segredos nesse gatilho."))

    # Docker
    for comp in [c for c in raiz.glob("*.y*ml") if not c.is_symlink() and re.match(r"(docker-)?compose", c.name)]:
        for i, l in enumerate(comp.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            m = re.search(r"['\"]?(?:(\d+\.\d+\.\d+\.\d+):)?(\d+):(\d+)['\"]?", l)
            if m and "ports" not in l and l.strip().startswith("-"):
                host_ip, _, interna = m.groups()
                if interna in PORTAS_SENSIVEIS and host_ip not in ("127.0.0.1",):
                    achados.append(Achado("ALTA", "BD-01", f"Porta de {PORTAS_SENSIVEIS[interna]} publicada", comp.name, i, resumo(l),
                                          "Remova a publicação ou use 127.0.0.1:porta. O Docker ignora o firewall do sistema (CLD-03)."))
    for df in procurar(raiz, "Dockerfile*"):
        if any(p in PASTAS_IGNORADAS for p in df.relative_to(raiz).parts):
            continue
        txt = df.read_text(encoding="utf-8", errors="replace")
        if not re.search(r"^\s*USER\s+(?!root\b)", txt, re.M | re.I):
            achados.append(Achado("MEDIA", "CLD-03", "Contêiner roda como root", df.relative_to(raiz).as_posix(), 0, "",
                                  "Adicione um usuário sem privilégios com USER."))

    # Supabase: tabelas sem RLS
    criadas, com_rls = {}, set()
    for sql in procurar(raiz, "*.sql"):
        if any(p in PASTAS_IGNORADAS for p in sql.relative_to(raiz).parts):
            continue
        txt = sql.read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r"create\s+table\s+(?:if\s+not\s+exists\s+)?([\w.\"]+)", txt, re.I):
            nome = m.group(1).replace('"', "").split(".")[-1].lower()
            esquema = m.group(1).replace('"', "").split(".")[0].lower() if "." in m.group(1) else "public"
            if esquema == "public":
                criadas.setdefault(nome, (sql.relative_to(raiz).as_posix(), txt.count("\n", 0, m.start()) + 1))
        for m in re.finditer(r"alter\s+table\s+(?:only\s+)?([\w.\"]+)\s+enable\s+row\s+level\s+security", txt, re.I):
            com_rls.add(m.group(1).replace('"', "").split(".")[-1].lower())
    if (raiz / "supabase").exists():
        for nome, (arq, n) in criadas.items():
            if nome not in com_rls:
                achados.append(Achado("ALTA", "BD-04", f"Tabela pública sem RLS: {nome}", arq, n, "",
                                      "Ative RLS e crie políticas por operação, testando com as identidades reais."))

    # Firebase
    for nome in ["firestore.rules", "storage.rules", "database.rules.json"]:
        for f in procurar(raiz, nome):
            if any(p in PASTAS_IGNORADAS for p in f.relative_to(raiz).parts):
                continue
            txt = f.read_text(encoding="utf-8", errors="replace")
            for i, l in enumerate(txt.splitlines(), 1):
                if re.search(r"allow\s+[\w, ]+:\s*if\s+true\s*;|allow\s+[\w, ]+;\s*$|if\s+request\.time\s*<|\"\.(?:read|write)\"\s*:\s*true", l):
                    achados.append(Achado("ALTA", "BD-04", "Regra do Firebase aberta", f.relative_to(raiz).as_posix(), i, resumo(l),
                                          "Exija request.auth e confira o dono do documento em cada regra."))
    return achados


def rodar(cmd: list[str], raiz: Path, tempo: int = 300) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, cwd=raiz, capture_output=True, text=True, timeout=tempo)
        return p.returncode, p.stdout + p.stderr
    except subprocess.TimeoutExpired:
        return -1, "tempo esgotado"
    except Exception as e:  # noqa: BLE001
        return -1, str(e)


def ferramentas(raiz: Path) -> tuple[list[Achado], list[str]]:
    achados, notas = [], []
    if shutil.which("gitleaks"):
        alvo = ["gitleaks", "git" if (raiz / ".git").exists() else "dir", "--redact", "--no-banner",
                "--report-format", "json", "--report-path", "-", "--exit-code", "0", str(raiz)]
        cod, saida = rodar(alvo, raiz)
        try:
            inicio = saida.index("[")
            itens = json.loads(saida[inicio:saida.rindex("]") + 1])
            for it in itens:
                achados.append(Achado("ALTA", "INF-07", f"gitleaks: {it.get('RuleID') or it.get('Description')}",
                                      it.get("File", "?"), int(it.get("StartLine") or 0),
                                      f"commit {str(it.get('Commit', ''))[:10]}" if it.get("Commit") else "[valor oculto]",
                                      "Trate como exposto mesmo que já tenha sido apagado: revogue e substitua (P03)."))
            notas.append(f"gitleaks: {len(itens)} achado(s), histórico {'incluído' if (raiz / '.git').exists() else 'não disponível'}.")
        except ValueError:
            notas.append("gitleaks: execução sem saída legível. Rode manualmente com --redact.")
    else:
        notas.append("gitleaks não instalado: o histórico do Git não foi verificado (INF-07).")
    for cfg in [".gitleaks.toml", ".gitleaksignore"]:
        if (raiz / cfg).exists():
            notas.append(f"O projeto tem {cfg}: confira se as exceções não escondem segredos reais.")

    if (raiz / "package.json").exists():
        if shutil.which("npm") and any((raiz / l).exists() for l in ["package-lock.json", "npm-shrinkwrap.json"]):
            cod, saida = rodar(["npm", "audit", "--json", "--omit=dev"], raiz)
            try:
                dados = json.loads(saida[saida.index("{"):])
                v = dados.get("metadata", {}).get("vulnerabilities", {})
                altas = v.get("critical", 0) + v.get("high", 0)
                notas.append(f"npm audit (produção): críticas {v.get('critical', 0)}, altas {v.get('high', 0)}, moderadas {v.get('moderate', 0)}.")
                if altas:
                    achados.append(Achado("ALTA", "DEV-01", f"{altas} dependência(s) com falha crítica ou alta", "package.json", 0, "",
                                          "Rode npm audit, atualize para versões corrigidas e repita os testes."))
            except Exception:
                notas.append("npm audit: não foi possível ler o resultado (sem rede?).")
        else:
            notas.append("npm audit não executado (npm ou package-lock.json ausente).")

    if (raiz / "requirements.txt").exists() or (raiz / "pyproject.toml").exists():
        if not shutil.which("pip-audit"):
            notas.append("pip-audit não instalado: dependências Python não auditadas.")
        elif not (raiz / "requirements.txt").exists():
            notas.append("pip-audit não executado: sem requirements.txt. Rode pip-audit no ambiente já instalado do projeto.")
        else:
            # --no-deps --disable-pip: audita as versões fixadas sem instalar nada,
            # porque instalar pacotes de um projeto desconhecido executa código dele.
            args = ["pip-audit", "-f", "json", "-r", "requirements.txt", "--no-deps", "--disable-pip"]
            cod, saida = rodar(args, raiz)
            try:
                dados = json.loads(saida[saida.index("{"):] if saida.lstrip().startswith("{") else saida[saida.index("["):])
                deps = dados["dependencies"] if isinstance(dados, dict) else dados
                vuln = [d for d in deps if d.get("vulns")]
                notas.append(f"pip-audit: {len(vuln)} pacote(s) com falha conhecida.")
                if vuln:
                    achados.append(Achado("ALTA", "DEV-01", f"{len(vuln)} pacote(s) Python com falha conhecida", "requirements.txt", 0,
                                          ", ".join(d["name"] for d in vuln[:8]), "Atualize para versões corrigidas e repita os testes."))
            except Exception:
                notas.append("pip-audit: não foi possível ler o resultado (exige versões fixadas com ==).")
    return achados, notas


def relatorio(raiz: Path, achados: list[Achado], notas: list[str]) -> str:
    unicos = {}
    for a in achados:
        unicos.setdefault((a.regra, a.titulo, a.arquivo, a.linha), a)
    achados = sorted(unicos.values(), key=lambda a: (ORDEM[a.gravidade], a.regra, a.arquivo, a.linha))
    cont = {g: sum(1 for a in achados if a.gravidade == g) for g in ORDEM}
    out = [f"# Verificação automática do Atlas\n\nProjeto: `{raiz.name}`\n\n",
           f"**ALTA {cont['ALTA']} · MÉDIA {cont['MEDIA']} · BAIXA {cont['BAIXA']}**\n\n",
           "Achados são indícios para revisão. Confirme cada um antes de corrigir e registre falsos positivos com o motivo. "
           "Esta verificação não cobre autorização, regras de negócio, pagamentos e fluxos legais: esses exigem revisão e os testes T01 a T56.\n\n"]
    if achados:
        out.append("| Gravidade | Regra | Problema | Local | Trecho | O que fazer |\n| --- | --- | --- | --- | --- | --- |\n")
        for a in achados:
            local = f"{a.arquivo}:{a.linha}" if a.linha else a.arquivo
            local = local.replace("|", "\\|").replace("`", "'")
            trecho = a.trecho.replace("|", "\\|").replace("`", "'")
            out.append(f"| {a.gravidade} | {a.regra} | {a.titulo} | `{local}` | {trecho} | {a.orientacao} |\n")
    else:
        out.append("Nenhum achado mecânico.\n")
    if notas:
        out.append("\n## Ferramentas externas\n\n" + "".join(f"- {n}\n" for n in notas))
    return "".join(out)


def main() -> int:
    ap = argparse.ArgumentParser(description="Verificação mecânica de segurança do Atlas")
    ap.add_argument("pasta", nargs="?", default=".")
    ap.add_argument("--saida", help="grava o relatório em Markdown neste arquivo")
    ap.add_argument("--sem-ferramentas", action="store_true", help="não roda gitleaks, npm audit e pip-audit")
    ap.add_argument("--ignorar", action="append", default=[], help="padrão glob de arquivos a ignorar (repetível)")
    args = ap.parse_args()

    raiz = Path(args.pasta).resolve()
    if not raiz.is_dir():
        print(f"Pasta não encontrada: {raiz}", file=sys.stderr)
        return 2
    achados = verificar_conteudo(raiz, args.ignorar) + verificar_estrutura(raiz)
    notas: list[str] = []
    if not args.sem_ferramentas:
        a2, notas = ferramentas(raiz)
        achados += a2
    texto = relatorio(raiz, achados, notas)
    if args.saida:
        Path(args.saida).write_text(texto, encoding="utf-8")
        print(f"Relatório gravado em {args.saida}")
    else:
        print(texto)
    return 1 if any(a.gravidade == "ALTA" for a in achados) else 0


if __name__ == "__main__":
    sys.exit(main())
