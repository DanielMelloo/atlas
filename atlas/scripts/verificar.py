#!/usr/bin/env python3
"""Verificação mecânica de segurança do Atlas.

Procura no projeto problemas detectáveis sem executar o código dele: segredos,
variáveis públicas sensíveis, SQL montado com texto (por AST em Python), TLS
desligado, CORS aberto, RLS pelo estado final das migrations, regras do Firebase,
portas expostas e versões não fixadas. Também roda gitleaks, auditoria de
dependências (osv-scanner ou npm/pnpm/yarn/pip-audit, inclusive em monorepos e
lockfiles de Poetry, uv e Pipenv) e Semgrep, quando instalados.

Uso:
    python3 verificar.py [pasta] [--saida relatorio.md] [--sem-ferramentas]
                         [--aceitar-incompleto] [--postgres-env VARIAVEL]

Resultado e código de saída:
    APROVADO    0  nenhum achado ALTA e tudo que se aplica foi verificado
    REPROVADO   1  há achado ALTA
    INCOMPLETO  3  sem achado ALTA, mas alguma verificação não pôde rodar
                   (com --aceitar-incompleto, sai com 0 e o relatório avisa)

Só usa a biblioteca padrão. Valores de segredos nunca são impressos.

Segurança do próprio verificador: arquivos que são links simbólicos são ignorados,
valores parecidos com segredos são mascarados, nenhuma dependência do projeto é
instalada e o git roda sem fsmonitor nem hooks. Mesmo assim, gitleaks, npm,
osv-scanner e Semgrep leem configurações do projeto. Para pastas baixadas de
terceiros que não vieram de um clone, use --sem-ferramentas ou um contêiner
descartável. A URL do Postgres é lida de variável de ambiente para não aparecer
na lista de processos.

Um achado é um indício para revisão, não uma prova. Ausência de achados
não prova que o projeto é seguro: as regras de autorização, pagamento e
lógica de negócio exigem revisão e testes (veja o atlas).
"""
from __future__ import annotations

import argparse
import ast
import base64
import fnmatch
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote, urlparse

try:
    import tomllib
except ImportError:  # Python < 3.11
    tomllib = None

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
    for _, _, _, padrao, _ in SEGREDOS:
        linha = re.sub(padrao, lambda m: m.group(0)[:4] + "***", linha)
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


# Marcadores de valor fictício. Só eles rebaixam um segredo; o nome do arquivo não,
# porque credenciais reais aparecem com frequência em .env.example e afins.
MARCADORES_FICTICIOS = re.compile(
    r"example|exemplo|xxxx|your[_-]|seu[_-]|sua[_-]|placeholder|changeme|change_me|dummy|fake|ficticio|fictício|0{8,}|1234567890",
    re.I)

# Títulos de PADROES que, em arquivos .py, são avaliados pela AST em vez de regex.
TITULOS_AST_PY = {
    "SQL montado com interpolação", "Desserialização insegura", "Execução dinâmica de código",
    "Comando de sistema com interpretador", "Verificação de certificado desligada",
    "JWT sem verificação de assinatura", "Senha com hash rápido", "Gerador não criptográfico para valor sensível",
}


# ---------------------------------------------------------------- AST de Python

SQL_PALAVRAS = re.compile(r"\b(select|insert|update|delete|where|from|into|values|set)\b", re.I)
NOMES_SENSIVEIS = re.compile(r"token|otp|code|codigo|código|senha|password|passwd|secret|segredo|nonce|salt|chave|key", re.I)
NOMES_SENHA = re.compile(r"password|passwd|senha|pwd", re.I)


def _nome(no: ast.AST) -> str:
    """Nome pontuado de uma chamada, como 'cur.execute' ou 'yaml.load'."""
    if isinstance(no, ast.Name):
        return no.id
    if isinstance(no, ast.Attribute):
        base = _nome(no.value)
        return f"{base}.{no.attr}" if base else no.attr
    if isinstance(no, ast.Call):
        return _nome(no.func)
    return ""


def _texto_constante(no: ast.AST) -> str:
    partes = []
    for filho in ast.walk(no):
        if isinstance(filho, ast.Constant) and isinstance(filho.value, str):
            partes.append(filho.value)
    return " ".join(partes)


def _sql_montado(no: ast.AST) -> bool:
    """Verdadeiro se o argumento é texto SQL montado com valores variáveis."""
    if isinstance(no, ast.JoinedStr):
        return any(isinstance(v, ast.FormattedValue) for v in no.values) and bool(SQL_PALAVRAS.search(_texto_constante(no)))
    if isinstance(no, ast.BinOp) and isinstance(no.op, (ast.Add, ast.Mod)):
        tem_variavel = any(not isinstance(lado, ast.Constant) for lado in (no.left, no.right))
        return tem_variavel and bool(SQL_PALAVRAS.search(_texto_constante(no)))
    if isinstance(no, ast.Call) and isinstance(no.func, ast.Attribute) and no.func.attr == "format":
        return bool(SQL_PALAVRAS.search(_texto_constante(no.func.value)))
    return False


def _kw(chamada: ast.Call, nome: str):
    for k in chamada.keywords:
        if k.arg == nome:
            return k.value
    return None


def _falso(no) -> bool:
    return isinstance(no, ast.Constant) and no.value is False


def _verdadeiro(no) -> bool:
    return isinstance(no, ast.Constant) and no.value is True


class AnalisePython(ast.NodeVisitor):
    def __init__(self, rel: str, linhas: list[str]):
        self.rel, self.linhas, self.achados = rel, linhas, []
        self.sql_montado: set[str] = set()  # variáveis que receberam SQL montado com valores

    def _add(self, no, gravidade, regra, titulo, orientacao):
        n = getattr(no, "lineno", 0)
        linha = self.linhas[n - 1] if 0 < n <= len(self.linhas) else ""
        self.achados.append(Achado(gravidade, regra, titulo, self.rel, n, resumo(linha), orientacao))

    def visit_Call(self, no: ast.Call):
        nome = _nome(no.func)
        ultimo = nome.split(".")[-1]

        primeiro = no.args[0] if no.args else None
        montado = primeiro is not None and (_sql_montado(primeiro) or
                                            (isinstance(primeiro, ast.Name) and primeiro.id in self.sql_montado))
        if ultimo in {"execute", "executemany", "executescript", "raw", "extra", "text", "RawSQL", "query"} and montado:
            self._add(no, "ALTA", "BD-02", "SQL montado com interpolação",
                      "Passe valores como parâmetros (?, %s ou :nome) separados do texto SQL.")

        if _verdadeiro(_kw(no, "shell")):
            self._add(no, "MEDIA", "VAL-03", "Comando de sistema com interpretador",
                      "Use subprocess com lista de argumentos e shell=False.")
        if nome in {"os.system", "os.popen", "commands.getoutput"}:
            self._add(no, "MEDIA", "VAL-03", "Comando de sistema com interpretador",
                      "Use subprocess com lista de argumentos e shell=False.")

        if nome in {"yaml.load", "yaml.load_all"}:
            loader = _kw(no, "Loader") or (no.args[1] if len(no.args) > 1 else None)
            if loader is None or not re.search(r"Safe", _nome(loader)):
                self._add(no, "ALTA", "VAL-03", "Desserialização insegura", "Use yaml.safe_load.")
        if nome in {"yaml.unsafe_load", "yaml.full_load", "pickle.load", "pickle.loads", "cPickle.loads",
                    "marshal.load", "marshal.loads", "dill.load", "dill.loads", "jsonpickle.decode", "shelve.open"}:
            self._add(no, "ALTA", "VAL-03", "Desserialização insegura", "Use JSON com esquema. Nunca desserialize dados externos.")

        if isinstance(no.func, ast.Name) and no.func.id in {"eval", "exec"}:
            self._add(no, "MEDIA", "VAL-03", "Execução dinâmica de código",
                      "Remova ou garanta que nenhum dado externo chegue aqui.")

        if _falso(_kw(no, "verify")) and not nome.startswith("jwt."):
            self._add(no, "ALTA", "IA-03", "Verificação de certificado desligada",
                      "Corrija a cadeia de certificados em vez de desligar a verificação.")
        if ultimo == "_create_unverified_context":
            self._add(no, "ALTA", "IA-03", "Verificação de certificado desligada",
                      "Use o contexto padrão do ssl.")

        if nome.endswith("jwt.decode") or nome == "decode" and "jwt" in self.rel.lower():
            opcoes = _kw(no, "options")
            sem_assinatura = isinstance(opcoes, ast.Dict) and any(
                isinstance(k, ast.Constant) and k.value == "verify_signature" and _falso(v)
                for k, v in zip(opcoes.keys, opcoes.values))
            algs = _kw(no, "algorithms")
            com_none = algs is not None and "none" in _texto_constante(algs).lower().split()
            if sem_assinatura or com_none or _falso(_kw(no, "verify")):
                self._add(no, "ALTA", "SES-03", "JWT sem verificação de assinatura",
                          "Verifique assinatura, algoritmo fixo, emissor, público e prazo.")

        if nome.split(".")[0] in {"hashlib"} and ultimo in {"md5", "sha1", "sha224", "sha256", "sha512", "new"}:
            usados = " ".join(_nome(a) for arg in no.args for a in ast.walk(arg) if isinstance(a, (ast.Name, ast.Attribute)))
            if NOMES_SENHA.search(usados):
                self._add(no, "ALTA", "AUT-04", "Senha com hash rápido",
                          "Use Argon2id (argon2-cffi) ou o hasher do framework.")
        self.generic_visit(no)

    def _random_em(self, valor: ast.AST) -> bool:
        return any(isinstance(c, ast.Call) and _nome(c.func).startswith("random.") for c in ast.walk(valor))

    def visit_Assign(self, no: ast.Assign):
        alvos = " ".join(_nome(t) for t in no.targets)
        for t in no.targets:
            if isinstance(t, ast.Name):
                if _sql_montado(no.value):
                    self.sql_montado.add(t.id)
                else:
                    self.sql_montado.discard(t.id)
        if NOMES_SENSIVEIS.search(alvos) and self._random_em(no.value):
            self._add(no, "MEDIA", "CRI-01", "Gerador não criptográfico para valor sensível",
                      "Use o módulo secrets (token_urlsafe, choice, randbelow).")
        for t in no.targets:
            if isinstance(t, ast.Attribute) and t.attr == "check_hostname" and _falso(no.value):
                self._add(no, "ALTA", "IA-03", "Verificação de certificado desligada", "Mantenha check_hostname ligado.")
            if isinstance(t, ast.Attribute) and t.attr == "verify_mode" and _nome(no.value).endswith("CERT_NONE"):
                self._add(no, "ALTA", "IA-03", "Verificação de certificado desligada", "Use CERT_REQUIRED.")
        self.generic_visit(no)

    def visit_Return(self, no: ast.Return):
        funcao = getattr(self, "_funcao", "")
        if no.value is not None and NOMES_SENSIVEIS.search(funcao) and self._random_em(no.value):
            self._add(no, "MEDIA", "CRI-01", "Gerador não criptográfico para valor sensível",
                      "Use o módulo secrets (token_urlsafe, choice, randbelow).")
        self.generic_visit(no)

    def visit_FunctionDef(self, no):
        anterior, self._funcao = getattr(self, "_funcao", ""), no.name
        self.generic_visit(no)
        self._funcao = anterior

    visit_AsyncFunctionDef = visit_FunctionDef


def analisar_python(texto: str, rel: str) -> list[Achado] | None:
    """Achados por AST, ou None se o arquivo não puder ser lido como Python 3."""
    try:
        arvore = ast.parse(texto)
    except (SyntaxError, ValueError):
        return None
    analise = AnalisePython(rel, texto.splitlines())
    analise.visit(arvore)
    return analise.achados


# ------------------------------------------------------------- conteúdo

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
        linhas = texto.splitlines()
        for g, r, t, rx, o in compilados_seg:
            for m in rx.finditer(texto):
                n = texto.count("\n", 0, m.start()) + 1
                ficticio = MARCADORES_FICTICIOS.search(m.group(0)) is not None
                grav = "BAIXA" if ficticio else g
                titulo = t + (" (valor parece fictício)" if ficticio else "")
                achados.append(Achado(grav, r, titulo, rel, n, "[valor oculto]", o))
        for n in eh_service_role_jwt(texto):
            achados.append(Achado("ALTA", "BD-04", "Chave service_role do Supabase", rel, n, "[valor oculto]",
                                  "Essa chave ignora RLS. Só pode existir no servidor e no cofre. Se foi versionada, gere outra (P03)."))
        if c.suffix.lower() == ".md":
            continue
        via_ast = analisar_python(texto, rel) if c.suffix.lower() == ".py" else None
        if via_ast is not None:
            achados += via_ast
        for g, r, t, rx, o in compilados:
            if via_ast is not None and t in TITULOS_AST_PY:
                continue
            for m in rx.finditer(texto):
                n = texto.count("\n", 0, m.start()) + 1
                linha = linhas[n - 1] if n - 1 < len(linhas) else ""
                if linha.lstrip().startswith(("#", "//", "*", "--")) and r != "INF-02":
                    continue
                achados.append(Achado(g, r, t, rel, n, resumo(linha, total=(r == "INF-02")), o))
    return achados


# ------------------------------------------------------------- RLS

def _sem_comentarios_sql(txt: str) -> str:
    """Remove comentários preservando as quebras de linha, para manter a numeração."""
    txt = re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), txt, flags=re.S)
    return re.sub(r"--[^\n]*", "", txt)


def _tabela(nome: str) -> tuple[str, str]:
    partes = nome.replace('"', "").lower().split(".")
    return (partes[0], partes[1]) if len(partes) > 1 else ("public", partes[0])


ID = r'((?:"[^"]+"|[\w]+)(?:\.(?:"[^"]+"|[\w]+))?)'
EVENTOS_SQL = [
    ("create", re.compile(rf"\bcreate\s+(?:unlogged\s+)?table\s+(?:if\s+not\s+exists\s+)?{ID}", re.I)),
    ("enable", re.compile(rf"\balter\s+table\s+(?:if\s+exists\s+)?(?:only\s+)?{ID}\s+enable\s+row\s+level\s+security", re.I)),
    ("disable", re.compile(rf"\balter\s+table\s+(?:if\s+exists\s+)?(?:only\s+)?{ID}\s+disable\s+row\s+level\s+security", re.I)),
    ("rename", re.compile(rf"\balter\s+table\s+(?:if\s+exists\s+)?(?:only\s+)?{ID}\s+rename\s+to\s+((?:\"[^\"]+\"|\w+))", re.I)),
    ("drop", re.compile(r"\bdrop\s+table\s+(?:if\s+exists\s+)?([^;]+?)(?:\s+cascade|\s+restrict)?\s*;", re.I)),
    ("policy", re.compile(rf"\bcreate\s+policy\s+(?:\"[^\"]+\"|\w+)\s+on\s+{ID}([^;]*);", re.I)),
]


def estado_rls(raiz: Path) -> tuple[dict, list[Achado]]:
    """Reproduz as migrations em ordem e devolve o estado final de RLS das tabelas públicas."""
    pasta = raiz / "supabase" / "migrations"
    if pasta.is_dir():
        arquivos_sql = sorted((p for p in procurar(pasta, "*.sql")), key=lambda p: p.relative_to(pasta).as_posix())
    else:
        arquivos_sql = sorted(procurar(raiz, "*.sql"), key=lambda p: p.relative_to(raiz).as_posix())
    tabelas: dict[tuple[str, str], dict] = {}
    abertas: list[Achado] = []
    for sql in arquivos_sql:
        rel = sql.relative_to(raiz).as_posix()
        txt = _sem_comentarios_sql(sql.read_text(encoding="utf-8", errors="replace"))
        eventos = []
        for tipo, rx in EVENTOS_SQL:
            for m in rx.finditer(txt):
                eventos.append((m.start(), tipo, m))
        for pos, tipo, m in sorted(eventos, key=lambda e: e[0]):
            linha = txt.count("\n", 0, pos) + 1
            if tipo == "create":
                tabelas[_tabela(m.group(1))] = {"rls": False, "arquivo": rel, "linha": linha}
            elif tipo in ("enable", "disable"):
                t = _tabela(m.group(1))
                if t in tabelas:
                    tabelas[t].update(rls=(tipo == "enable"), arquivo=rel, linha=linha)
            elif tipo == "rename":
                antiga = _tabela(m.group(1))
                if antiga in tabelas:
                    tabelas[(antiga[0], m.group(2).replace('"', "").lower())] = tabelas.pop(antiga)
            elif tipo == "drop":
                for nome in m.group(1).split(","):
                    tabelas.pop(_tabela(nome.strip()), None)
            elif tipo == "policy":
                corpo = re.sub(r"\s+", " ", m.group(2).lower())
                if re.search(r"(using|with check)\s*\(\s*true\s*\)", corpo):
                    papeis = re.search(r"\bto\s+([\w\s,]+?)(?:\s+using|\s+with|$)", corpo)
                    quem = papeis.group(1).strip() if papeis else "public"
                    abertas.append(Achado("MEDIA", "BD-04", f"Política RLS aberta (true) em {_tabela(m.group(1))[1]} para {quem}",
                                          rel, linha, "", "Confirme que o acesso irrestrito é intencional, como num catálogo público. "
                                          "Para dados de usuários, compare com auth.uid()."))
    return tabelas, abertas


def rls_no_banco(var: str) -> tuple[list[Achado], str | None]:
    """Consulta o estado real de RLS num Postgres. A URL vem de uma variável de ambiente."""
    url = os.environ.get(var)
    if not url:
        return [], f"variável {var} não definida"
    if not shutil.which("psql"):
        return [], "psql não instalado"
    u = urlparse(url)
    env = dict(os.environ, PGHOST=u.hostname or "", PGPORT=str(u.port or 5432), PGUSER=unquote(u.username or ""),
               PGPASSWORD=unquote(u.password or ""), PGDATABASE=(u.path or "/postgres").lstrip("/") or "postgres",
               PGSSLMODE=os.environ.get("PGSSLMODE", "require"), PGCONNECT_TIMEOUT="15")
    consulta = (
        "select 't', c.relname, c.relrowsecurity::text from pg_class c join pg_namespace n on n.oid = c.relnamespace "
        "where n.nspname = 'public' and c.relkind in ('r','p') "
        "union all select 'p', tablename || ' / ' || policyname, array_to_string(roles, ',') from pg_policies "
        "where schemaname = 'public' and (qual = 'true' or with_check = 'true');")
    try:
        p = subprocess.run(["psql", "-X", "-At", "-F", "|", "-v", "ON_ERROR_STOP=1", "-c", consulta],
                           env=env, capture_output=True, text=True, timeout=60)
    except Exception as e:  # noqa: BLE001
        return [], f"falha ao executar psql: {type(e).__name__}"
    if p.returncode:
        return [], "psql não conseguiu consultar o banco (confira a URL, a rede e as permissões)"
    achados = []
    for linha in p.stdout.splitlines():
        tipo, nome, valor = (linha.split("|") + ["", ""])[:3]
        if tipo == "t" and valor == "false":
            achados.append(Achado("ALTA", "BD-04", f"Tabela sem RLS no banco: {nome}", f"banco ({var})", 0, "",
                                  "Ative RLS e crie políticas por operação."))
        elif tipo == "p":
            achados.append(Achado("MEDIA", "BD-04", f"Política aberta no banco: {nome} para {valor}", f"banco ({var})", 0, "",
                                  "Confirme que o acesso irrestrito é intencional."))
    return achados, None


# ------------------------------------------------------------- estrutura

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
            if m and not re.fullmatch(r"[0-9a-f]{40}", m.group(2)):
                achados.append(Achado("BAIXA", "INF-04", "Ação de CI sem hash fixo", wf.relative_to(raiz).as_posix(), i,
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

    # Imagens de contêiner em workflows sem digest
    for wf in [w for w in procurar(raiz, "*.y*ml") if w.parent == raiz / ".github" / "workflows"]:
        for i, l in enumerate(wf.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            m = re.search(r"(?:docker\s+run\b[^\n]*?\s|image:\s*['\"]?|container:\s*['\"]?)((?:[\w.-]+/)+[\w.-]+:[\w.-]+)(?!@sha256)", l)
            if m and "@sha256:" not in l:
                achados.append(Achado("BAIXA", "INF-04", "Imagem de contêiner fixada só por tag", wf.relative_to(raiz).as_posix(), i,
                                      resumo(l), "Fixe por digest (imagem@sha256:...) ou use o binário oficial conferido por SHA-256."))

    # RLS: estado final das migrations
    if (raiz / "supabase").exists():
        tabelas, abertas = estado_rls(raiz)
        for (esquema, nome), info in sorted(tabelas.items()):
            if esquema == "public" and not info["rls"]:
                achados.append(Achado("ALTA", "BD-04", f"Tabela pública sem RLS: {nome}", info["arquivo"], info["linha"], "",
                                      "Ative RLS e crie políticas por operação, testando com as identidades reais."))
        achados += abertas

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


# ------------------------------------------------------------- ferramentas externas

def rodar(cmd: list[str], pasta: Path, tempo: int = 300, env: dict | None = None) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, cwd=pasta, capture_output=True, text=True, timeout=tempo, env=env)
        return p.returncode, p.stdout + p.stderr
    except subprocess.TimeoutExpired:
        return -1, "tempo esgotado"
    except Exception as e:  # noqa: BLE001
        return -1, str(e)


def _json_em(saida: str):
    """Primeiro documento JSON válido da saída, na ordem em que aparece (objeto ou lista).

    A saída mistura stdout e stderr; linhas coloridas como "[90m" são puladas.
    """
    decodificador = json.JSONDecoder()
    tentativas = 0
    for m in re.finditer(r"[\[{]", saida):
        tentativas += 1
        if tentativas > 500:
            break
        try:
            return decodificador.raw_decode(saida[m.start():])[0]
        except ValueError:
            continue
    raise ValueError("sem JSON")


LOCKFILES = {
    "package-lock.json": "npm", "npm-shrinkwrap.json": "npm", "pnpm-lock.yaml": "pnpm", "yarn.lock": "yarn",
    "bun.lock": "bun", "bun.lockb": "bun", "poetry.lock": "poetry", "uv.lock": "uv", "Pipfile.lock": "pipenv",
    "go.sum": "go", "Cargo.lock": "cargo", "Gemfile.lock": "ruby", "composer.lock": "php",
}


def encontrar_manifestos(raiz: Path) -> list[tuple[Path, str]]:
    achados = []
    for c in percorrer(raiz):
        if c.name in LOCKFILES:
            achados.append((c, LOCKFILES[c.name]))
        elif re.fullmatch(r"requirements[\w.-]*\.txt", c.name):
            achados.append((c, "requirements"))
    return sorted(achados, key=lambda x: x[0].as_posix())


def _requisitos_de_lock(arquivo: Path, tipo: str) -> list[str]:
    """Converte poetry.lock, uv.lock e Pipfile.lock em linhas nome==versão, sem instalar nada."""
    if tipo in ("poetry", "uv"):
        if tomllib is None:
            raise ValueError("tomllib exige Python 3.11+")
        dados = tomllib.loads(arquivo.read_text(encoding="utf-8"))
        return [f"{p['name']}=={p['version']}" for p in dados.get("package", []) if p.get("name") and p.get("version")
                and not (isinstance(p.get("source"), dict) and ("editable" in p["source"] or "virtual" in p["source"]))]
    if tipo == "pipenv":
        dados = json.loads(arquivo.read_text(encoding="utf-8"))
        return [f"{n}{v['version']}" for n, v in dados.get("default", {}).items() if isinstance(v, dict) and v.get("version")]
    return []


def _contar_npm(dados: dict) -> tuple[int, int]:
    v = dados.get("metadata", {}).get("vulnerabilities", {})
    return v.get("critical", 0) + v.get("high", 0), v.get("moderate", 0) + v.get("low", 0)


def auditar_dependencias(raiz: Path) -> tuple[list[Achado], list[str], list[str]]:
    """Audita todos os lockfiles do projeto, inclusive monorepos. Devolve achados, notas e pendências."""
    achados, notas, incompletas = [], [], []
    manifestos = encontrar_manifestos(raiz)
    if not manifestos:
        return achados, ["Nenhum lockfile ou requirements encontrado."], incompletas

    if shutil.which("osv-scanner"):
        cod, saida = rodar(["osv-scanner", "scan", "source", "-r", "--format", "json", str(raiz)], raiz, 600)
        if "unknown command" in saida.lower() or "no help topic" in saida.lower():
            cod, saida = rodar(["osv-scanner", "-r", "--format", "json", str(raiz)], raiz, 600)
        try:
            dados = _json_em(saida)
            total = 0
            for res in dados.get("results", []):
                origem = Path(res.get("source", {}).get("path", "?"))
                try:
                    origem_rel = origem.relative_to(raiz).as_posix()
                except ValueError:
                    origem_rel = origem.name
                for pac in res.get("packages", []):
                    if not pac.get("vulnerabilities"):
                        continue
                    total += 1
                    notas_sev = [float(g["max_severity"]) for g in pac.get("groups", []) if str(g.get("max_severity", "")).replace(".", "", 1).isdigit()]
                    grav = "ALTA" if notas_sev and max(notas_sev) >= 7 else "MEDIA"
                    p = pac.get("package", {})
                    achados.append(Achado(grav, "DEV-01", f"Dependência com falha conhecida: {p.get('name')} {p.get('version')}",
                                          origem_rel, 0, ", ".join(v.get("id", "") for v in pac["vulnerabilities"][:3]),
                                          "Atualize para a versão corrigida e repita os testes."))
            notas.append(f"osv-scanner: {len(manifestos)} manifesto(s), {total} pacote(s) com falha conhecida.")
            return achados, notas, incompletas
        except (ValueError, AttributeError):
            notas.append("osv-scanner: resultado ilegível. Caindo para as ferramentas de cada ecossistema.")

    for arquivo, tipo in manifestos:
        pasta, rel = arquivo.parent, arquivo.relative_to(raiz).as_posix()
        if tipo in ("npm", "pnpm"):
            ferramenta = "npm" if tipo == "npm" else "pnpm"
            if not shutil.which(ferramenta):
                incompletas.append(f"{rel}: {ferramenta} não instalado")
                continue
            cmd = ["npm", "audit", "--json", "--omit=dev"] if tipo == "npm" else ["pnpm", "audit", "--json", "--prod"]
            _, saida = rodar(cmd, pasta)
            try:
                altas, outras = _contar_npm(_json_em(saida))
            except (ValueError, AttributeError):
                incompletas.append(f"{rel}: {ferramenta} audit sem resultado legível (sem rede?)")
                continue
            notas.append(f"{ferramenta} audit em {rel}: {altas} crítica(s) ou alta(s), {outras} outra(s).")
            if altas:
                achados.append(Achado("ALTA", "DEV-01", f"{altas} dependência(s) com falha crítica ou alta", rel, 0, "",
                                      f"Rode {ferramenta} audit, atualize para versões corrigidas e repita os testes."))
        elif tipo == "yarn":
            if not shutil.which("yarn"):
                incompletas.append(f"{rel}: yarn não instalado")
                continue
            _, versao = rodar(["yarn", "--version"], pasta, 30)
            if not versao.strip().startswith("1."):
                incompletas.append(f"{rel}: Yarn 2+ exige osv-scanner para auditoria")
                continue
            _, saida = rodar(["yarn", "audit", "--json", "--groups", "dependencies"], pasta)
            resumo_yarn = None
            for linha_json in saida.splitlines():
                try:
                    obj = json.loads(linha_json)
                except ValueError:
                    continue
                if obj.get("type") == "auditSummary":
                    resumo_yarn = obj.get("data", {}).get("vulnerabilities", {})
            if resumo_yarn is None:
                incompletas.append(f"{rel}: yarn audit sem resultado legível (sem rede?)")
                continue
            altas = resumo_yarn.get("critical", 0) + resumo_yarn.get("high", 0)
            notas.append(f"yarn audit em {rel}: {altas} crítica(s) ou alta(s).")
            if altas:
                achados.append(Achado("ALTA", "DEV-01", f"{altas} dependência(s) com falha crítica ou alta", rel, 0, "",
                                      "Atualize para versões corrigidas e repita os testes."))
        elif tipo in ("requirements", "poetry", "uv", "pipenv"):
            if not shutil.which("pip-audit"):
                incompletas.append(f"{rel}: pip-audit não instalado")
                continue
            temporario = None
            try:
                if tipo == "requirements":
                    linhas_req, soltas = [], []
                    for linha in arquivo.read_text(encoding="utf-8", errors="replace").splitlines():
                        limpa = linha.split("#")[0].strip()
                        if not limpa or limpa.startswith("-"):
                            continue
                        (linhas_req if re.match(r"^[A-Za-z0-9_.\[\],-]+==[^,;]+$", limpa) else soltas).append(limpa)
                    if soltas:
                        incompletas.append(f"{rel}: {len(soltas)} dependência(s) sem versão fixa não auditada(s), como "
                                           f"{re.split(r'[<>=!~\[ ]', soltas[0])[0]}")
                        achados.append(Achado("BAIXA", "INF-04", f"{len(soltas)} dependência(s) Python sem versão fixa", rel, 0, "",
                                              "Fixe as versões com lock (pip-tools, uv ou poetry) para instalação reproduzível e auditoria."))
                    temporario = tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8")
                    temporario.write("\n".join(linhas_req) + "\n")
                    temporario.close()
                    alvo = Path(temporario.name)
                else:
                    linhas_req = _requisitos_de_lock(arquivo, tipo)
                    temporario = tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8")
                    temporario.write("\n".join(linhas_req) + "\n")
                    temporario.close()
                    alvo = Path(temporario.name)
                # --no-deps --disable-pip: audita as versões fixadas sem instalar nada,
                # porque instalar pacotes de um projeto desconhecido executa código dele.
                _, saida = rodar(["pip-audit", "-f", "json", "-r", str(alvo), "--no-deps", "--disable-pip"], pasta)
                dados = _json_em(saida)
                deps = dados["dependencies"] if isinstance(dados, dict) else dados
                vuln = [d for d in deps if d.get("vulns")]
                notas.append(f"pip-audit em {rel}: {len(vuln)} pacote(s) com falha conhecida.")
                if vuln:
                    achados.append(Achado("ALTA", "DEV-01", f"{len(vuln)} pacote(s) Python com falha conhecida", rel, 0,
                                          ", ".join(d["name"] for d in vuln[:8]), "Atualize para versões corrigidas e repita os testes."))
            except (ValueError, KeyError, AttributeError, OSError):
                incompletas.append(f"{rel}: pip-audit sem resultado legível (versões sem == ou sem rede?)")
            finally:
                if temporario is not None:
                    os.unlink(temporario.name)
        else:
            incompletas.append(f"{rel}: ecossistema {tipo} exige osv-scanner para auditoria")
    return achados, notas, incompletas


def executar_gitleaks(raiz: Path) -> tuple[list[Achado], list[str], list[str]]:
    achados, notas, incompletas = [], [], []
    tem_git = (raiz / ".git").exists()
    if not shutil.which("gitleaks"):
        incompletas.append("gitleaks não instalado: " + ("histórico do Git e arquivos não verificados por ele" if tem_git else "arquivos não verificados por ele"))
        return achados, notas, incompletas
    alvo = ["gitleaks", "git" if tem_git else "dir", "--redact", "--no-banner",
            "--report-format", "json", "--report-path", "-", "--exit-code", "0", str(raiz)]
    _, saida = rodar(alvo, raiz)
    try:
        itens = _json_em(saida)
        if not isinstance(itens, list):
            raise ValueError
    except ValueError:
        incompletas.append("gitleaks executou, mas o resultado não pôde ser lido")
        return achados, notas, incompletas
    for it in itens:
        achados.append(Achado("ALTA", "INF-07", f"gitleaks: {it.get('RuleID') or it.get('Description')}",
                              it.get("File", "?"), int(it.get("StartLine") or 0),
                              f"commit {str(it.get('Commit', ''))[:10]}" if it.get("Commit") else "[valor oculto]",
                              "Trate como exposto mesmo que já tenha sido apagado: revogue e substitua (P03)."))
    notas.append(f"gitleaks: {len(itens)} achado(s), histórico {'incluído' if tem_git else 'não disponível'}.")
    for cfg in [".gitleaks.toml", ".gitleaksignore"]:
        if (raiz / cfg).exists():
            notas.append(f"O projeto tem {cfg}: confira se as exceções não escondem segredos reais.")
    return achados, notas, incompletas


SEVERIDADE_SEMGREP = {"ERROR": "ALTA", "WARNING": "MEDIA", "INFO": "BAIXA"}


def executar_semgrep(raiz: Path, config: str) -> tuple[list[Achado], list[str], list[str]]:
    """Análise semântica opcional. Sem Semgrep, o resultado não fica incompleto, só menos profundo."""
    if not shutil.which("semgrep"):
        return [], ["Semgrep não instalado: análise semântica de JavaScript/TypeScript e outras linguagens não executada (opcional)."], []
    cmd = ["semgrep", "scan", "--config", config, "--json", "--metrics=off", "--quiet", "--timeout", "30"]
    for pasta in sorted(PASTAS_IGNORADAS):
        cmd += ["--exclude", pasta]
    cmd.append(str(raiz))
    env = dict(os.environ, SEMGREP_ENABLE_VERSION_CHECK="0", SEMGREP_SEND_METRICS="off")
    _, saida = rodar(cmd, raiz, 900, env=env)
    try:
        dados = _json_em(saida)
        resultados = dados["results"]
    except (ValueError, KeyError, TypeError):
        return [], [], [f"Semgrep executou com a configuração {config}, mas o resultado não pôde ser lido"]
    achados = []
    for r in resultados:
        caminho = Path(r.get("path", "?"))
        try:
            rel = (caminho if caminho.is_absolute() else raiz / caminho).resolve().relative_to(raiz).as_posix()
        except ValueError:
            rel = caminho.as_posix()
        extra = r.get("extra", {})
        achados.append(Achado(SEVERIDADE_SEMGREP.get(extra.get("severity", ""), "MEDIA"), "SEMGREP",
                              r.get("check_id", "regra").split(".")[-1], rel, int(r.get("start", {}).get("line", 0)), "",
                              mascarar(str(extra.get("message", ""))[:200]).replace("\n", " ")))
    return achados, [f"Semgrep ({config}): {len(achados)} achado(s)."], []


# ------------------------------------------------------------- relatório

def relatorio(raiz: Path, achados: list[Achado], notas: list[str], incompletas: list[str], aceitar_incompleto: bool) -> tuple[str, str]:
    unicos = {}
    for a in achados:
        unicos.setdefault((a.regra, a.titulo, a.arquivo, a.linha), a)
    achados = sorted(unicos.values(), key=lambda a: (ORDEM[a.gravidade], a.regra, a.arquivo, a.linha))
    cont = {g: sum(1 for a in achados if a.gravidade == g) for g in ORDEM}
    if cont["ALTA"]:
        status = "REPROVADO"
    elif incompletas:
        status = "INCOMPLETO (aceito por opção)" if aceitar_incompleto else "INCOMPLETO"
    else:
        status = "APROVADO"
    out = [f"# Verificação automática do Atlas\n\nProjeto: `{raiz.name}`\n\n",
           f"**Resultado: {status}**\n\n",
           f"**ALTA {cont['ALTA']} · MÉDIA {cont['MEDIA']} · BAIXA {cont['BAIXA']}**\n\n"]
    if incompletas:
        out.append("A verificação não cobriu tudo:\n\n" + "".join(f"- {i}\n" for i in incompletas) + "\n")
    out.append("Achados são indícios para revisão. Confirme cada um antes de corrigir e registre falsos positivos com o motivo. "
               "Esta verificação não cobre autorização, regras de negócio, pagamentos e fluxos legais: esses exigem revisão e os testes T01 a T56.\n\n")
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
    return "".join(out), status


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Verificação mecânica de segurança do Atlas",
        epilog="Códigos de saída: 0 aprovado, 1 achado ALTA, 3 verificação incompleta, 2 erro de uso.")
    ap.add_argument("pasta", nargs="?", default=".")
    ap.add_argument("--saida", help="grava o relatório em Markdown neste arquivo")
    ap.add_argument("--sem-ferramentas", action="store_true",
                    help="não roda gitleaks, auditoria de dependências nem Semgrep (o resultado fica INCOMPLETO)")
    ap.add_argument("--aceitar-incompleto", action="store_true",
                    help="sai com 0 em vez de 3 quando não há achado ALTA mas a verificação não cobriu tudo")
    ap.add_argument("--semgrep-config", default="p/default",
                    help="configuração do Semgrep (padrão: p/default, baixada do registro do Semgrep)")
    ap.add_argument("--postgres-env", metavar="VARIAVEL",
                    help="nome da variável de ambiente com a URL de um Postgres para conferir RLS no banco real "
                         "(use homologação ou um usuário só leitura)")
    ap.add_argument("--ignorar", action="append", default=[], help="padrão glob de arquivos a ignorar (repetível)")
    args = ap.parse_args()

    raiz = Path(args.pasta).resolve()
    if not raiz.is_dir():
        print(f"Pasta não encontrada: {raiz}", file=sys.stderr)
        return 2
    achados = verificar_conteudo(raiz, args.ignorar) + verificar_estrutura(raiz)
    notas: list[str] = []
    incompletas: list[str] = []
    if args.postgres_env:
        a2, erro = rls_no_banco(args.postgres_env)
        achados += a2
        if erro:
            incompletas.append(f"RLS no banco não verificado: {erro}")
        else:
            notas.append(f"RLS conferido no banco indicado por {args.postgres_env}.")
    if args.sem_ferramentas:
        incompletas.append("ferramentas externas desativadas por --sem-ferramentas (histórico do Git e dependências não auditados)")
    else:
        for executar in (executar_gitleaks, auditar_dependencias, lambda r: executar_semgrep(r, args.semgrep_config)):
            a2, n2, i2 = executar(raiz)
            achados += a2
            notas += n2
            incompletas += i2
    texto, status = relatorio(raiz, achados, notas, incompletas, args.aceitar_incompleto)
    if args.saida:
        Path(args.saida).write_text(texto, encoding="utf-8")
        print(f"Relatório gravado em {args.saida} · {status}")
    else:
        print(texto)
    if status == "REPROVADO":
        return 1
    if status == "INCOMPLETO":
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
