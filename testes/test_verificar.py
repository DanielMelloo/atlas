"""Testes do verificador (T10, T43, T50 aplicados à própria ferramenta).

Rode com: python3 -m unittest discover -s testes -v
"""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

VERIFICADOR = Path(__file__).resolve().parent.parent / "atlas" / "scripts" / "verificar.py"
sys.path.insert(0, str(VERIFICADOR.parent))
import verificar  # noqa: E402


def rodar(pasta: Path, *extra: str) -> tuple[int, str]:
    p = subprocess.run([sys.executable, str(VERIFICADOR), str(pasta), "--sem-ferramentas", *extra],
                       capture_output=True, text=True, timeout=120)
    return p.returncode, p.stdout


def linhas_de_achados(saida: str) -> list[str]:
    return [l for l in saida.splitlines() if l.startswith(("| ALTA", "| MEDIA", "| BAIXA"))]


def escrever(base: Path, rel: str, texto: str) -> None:
    f = base / rel
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(texto, encoding="utf-8")


class TestVerificador(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_projeto_limpo_sem_ferramentas_fica_incompleto(self):
        escrever(self.dir, "app.py", 'cur.execute("select * from t where id = %s", [uid])\n')
        cod, saida = rodar(self.dir)
        self.assertEqual(cod, 3)
        self.assertIn("Resultado: INCOMPLETO", saida)
        self.assertIn("ALTA 0 · MÉDIA 0 · BAIXA 0", saida)
        cod, saida = rodar(self.dir, "--aceitar-incompleto")
        self.assertEqual(cod, 0)
        self.assertIn("INCOMPLETO (aceito por opção)", saida)

    def test_achado_alta_reprova_mesmo_com_aceitar_incompleto(self):
        escrever(self.dir, "a.py", "import yaml\nyaml.load(x)\n")
        cod, saida = rodar(self.dir, "--aceitar-incompleto")
        self.assertEqual(cod, 1)
        self.assertIn("Resultado: REPROVADO", saida)

    def test_ferramenta_ausente_nao_aprova(self):
        escrever(self.dir, "a.py", "x = 1\n")
        escrever(self.dir, "svc/go.sum", "")
        env = dict(os.environ, PATH="/nonexistent")
        p = subprocess.run([sys.executable, str(VERIFICADOR), str(self.dir)], capture_output=True, text=True, env=env, timeout=120)
        self.assertEqual(p.returncode, 3)
        self.assertIn("gitleaks não instalado", p.stdout)
        self.assertIn("go.sum", p.stdout)

    def test_rls_considera_ordem_das_migrations(self):
        escrever(self.dir, "supabase/migrations/20260101_init.sql",
                 "create table public.a (id int);\ncreate table public.b (id int);\ncreate table public.c (id int);\n"
                 "create table public.d (id int);\ncreate table public.e (id int);\ncreate table privado.f (id int);\n"
                 "alter table public.a enable row level security;\nalter table public.b enable row level security;\n"
                 "-- alter table public.c enable row level security;\n"
                 "/* alter table public.d enable row level security; */\n"
                 "alter table if exists only public.d enable row level security;\n")
        escrever(self.dir, "supabase/migrations/20260201_mudancas.sql",
                 "alter table public.b disable row level security;\ndrop table if exists public.e cascade;\n"
                 "alter table public.a rename to a2;\n"
                 "create policy leitura on public.a2 for select to anon using (true);\n")
        _, saida = rodar(self.dir)
        sem_rls = sorted(l.split("Tabela pública sem RLS: ")[1].split(" ")[0] for l in linhas_de_achados(saida) if "sem RLS" in l)
        self.assertEqual(sem_rls, ["b", "c"])
        self.assertIn("Política RLS aberta (true) em a2 para anon", saida)

    def test_arquivo_de_exemplo_nao_rebaixa_credencial_real(self):
        escrever(self.dir, ".env.example", "A=AKIA" + "QWERTYUIOPASDFGH\nB=AKIAIOSFODNN7EXAMPLE\n")
        _, saida = rodar(self.dir)
        aws = [l for l in linhas_de_achados(saida) if "Chave de acesso AWS" in l]
        self.assertTrue(any(l.startswith("| ALTA") and ":1`" in l for l in aws), aws)
        self.assertTrue(any(l.startswith("| BAIXA") and "fictício" in l and ":2`" in l for l in aws), aws)

    def test_ast_python_sem_falsos_positivos(self):
        escrever(self.dir, "a.py",
                 "def busca(cur, x):\n"
                 "    q = f'SELECT * FROM t WHERE id = {x}'\n"
                 "    cur.execute(q)\n"
                 "    cur.execute('select * from t where id = %s', (x,))\n"
                 "    log = 'select me' + x\n"
                 "cor = random.choice(['azul'])\n"
                 "otp = random.randint(1, 9)\n"
                 "yaml.load(b, Loader=yaml.SafeLoader)\n"
                 "subprocess.run(['ls', d])\n")
        _, saida = rodar(self.dir)
        achados = linhas_de_achados(saida)
        self.assertEqual(len([l for l in achados if "BD-02" in l]), 1)
        self.assertIn("a.py:3", " ".join(l for l in achados if "BD-02" in l))
        self.assertEqual(len([l for l in achados if "CRI-01" in l]), 1)
        self.assertFalse(any("VAL-03" in l for l in achados))

    def test_manifestos_de_monorepo_e_locks_python(self):
        escrever(self.dir, "apps/web/package-lock.json", "{}")
        escrever(self.dir, "apps/old/pnpm-lock.yaml", "")
        escrever(self.dir, "apps/y/yarn.lock", "")
        escrever(self.dir, "apps/api/uv.lock", 'version = 1\n[[package]]\nname = "api"\nversion = "0.1.0"\n'
                                               'source = { editable = "." }\n[[package]]\nname = "requests"\nversion = "2.19.0"\n')
        escrever(self.dir, "libs/py/poetry.lock", '[[package]]\nname = "pyyaml"\nversion = "5.3"\n')
        escrever(self.dir, "requirements-dev.txt", "pytest==8.0.0\n")
        tipos = sorted(t for _, t in verificar.encontrar_manifestos(self.dir))
        self.assertEqual(tipos, ["npm", "pnpm", "poetry", "requirements", "uv", "yarn"])
        self.assertEqual(verificar._requisitos_de_lock(self.dir / "apps/api/uv.lock", "uv"), ["requests==2.19.0"])
        self.assertEqual(verificar._requisitos_de_lock(self.dir / "libs/py/poetry.lock", "poetry"), ["pyyaml==5.3"])

    def test_mascara_formatos_conhecidos_em_mensagens(self):
        texto = verificar.mascarar("mensagem com sk_live_" + "AAAAAAAAAAAAAAAAAAAAAAAA dentro")
        self.assertNotIn("AAAAAAAAAAAAAAAA", texto)

    def test_detecta_padroes_principais(self):
        escrever(self.dir, "src/api.js",
                 "db.query(`SELECT * FROM u WHERE id = ${req.query.id}`)\n"
                 "fetch(u, { agent: new https.Agent({ rejectUnauthorized: false }) })\n")
        escrever(self.dir, "src/app.py",
                 'cur.execute(f"SELECT * FROM x WHERE id={uid}")\n'
                 "data = yaml.load(body)\n"
                 'jwt.decode(t, options={"verify_signature": False})\n')
        escrever(self.dir, "supabase/migrations/001.sql", "create table public.pedidos (id int);\n")
        escrever(self.dir, "firestore.rules", "allow read, write: if true;\n")
        escrever(self.dir, "docker-compose.yml", 'services:\n  db:\n    ports:\n      - "5432:5432"\n')
        cod, saida = rodar(self.dir)
        self.assertEqual(cod, 1)
        for regra in ["BD-02", "IA-03", "VAL-03", "SES-03", "BD-04", "BD-01"]:
            self.assertIn(f"| {regra} |", saida, regra)
        self.assertIn("Tabela pública sem RLS: pedidos", saida)

    def test_segredos_nunca_aparecem_no_relatorio(self):
        segredo = "sk_live_" + "A1b2C3d4E5f6G7h8I9j0K1l2"
        escrever(self.dir, "a.js", f'const k = "{segredo}"\n')
        # Valores fictícios montados por partes para não parecerem segredos no próprio repositório.
        escrever(self.dir, ".env", "NEXT_PUBLIC_SUPABASE_SERVICE_ROLE_KEY=" + "valor" + "Secreto123\n"
                                   "DATABASE_URL=postgres://u:" + "senhaForte99" + "@db:5432/x\n")
        escrever(self.dir, "b.py", 'jwt.decode(t, "aB3kLm9QxZ2pR7tYw1Vn5sD", options={"verify_signature": False})\n')
        cod, saida = rodar(self.dir)
        self.assertEqual(cod, 1)
        for valor in [segredo, "valorSecreto123", "senhaForte99", "aB3kLm9QxZ2pR7tYw1Vn5sD"]:
            self.assertNotIn(valor, saida)
        self.assertIn("NEXT_PUBLIC_SUPABASE_SERVICE_ROLE_KEY=***", saida)

    @unittest.skipIf(os.name == "nt", "links simbólicos exigem privilégio no Windows")
    def test_nao_segue_links_simbolicos(self):
        with tempfile.TemporaryDirectory() as fora:
            alvo = Path(fora) / "privado.py"
            alvo.write_text("DEBUG = True  # conteudo-de-fora-XYZ\n", encoding="utf-8")
            (self.dir / "link.py").symlink_to(alvo)
            (self.dir / "pasta").symlink_to(fora, target_is_directory=True)
            _, saida = rodar(self.dir)
            self.assertNotIn("conteudo-de-fora-XYZ", saida)

    def test_pastas_com_nome_do_atlas_nao_escondem_codigo(self):
        sql = 'cur.execute(f"SELECT * FROM t WHERE id={x}")\n'
        escrever(self.dir, "atlas/scripts/x.py", sql)
        escrever(self.dir, "atlas/references/y.py", sql)
        escrever(self.dir, ".atlas/z.py", sql)
        _, saida = rodar(self.dir)
        self.assertEqual(saida.count("| BD-02 |"), 3)


    def test_le_lista_json_com_ruido_do_stderr(self):
        # Saída real do gitleaks: lista JSON seguida de linhas coloridas no stderr.
        self.assertEqual(verificar._json_em('[\n {"a": 1}\n]\n\x1b[90mINF\x1b[0m'), [{"a": 1}])
        self.assertEqual(verificar._json_em('\x1b[90m6PM\x1b[0m x\n{"b": 2}'), {"b": 2})

    def test_requirements_com_faixas_audita_as_fixas_e_declara_as_soltas(self):
        escrever(self.dir, "requirements.txt", "django==5.2.16\nrequests>=2.32,<3\n")
        cod, saida = rodar(self.dir)  # --sem-ferramentas: só a checagem estrutural
        achados, notas, pendentes = verificar.auditar_dependencias(self.dir) if verificar.shutil.which("pip-audit") else ([], [], ["sem pip-audit"])
        if verificar.shutil.which("pip-audit"):
            self.assertTrue(any("sem versão fixa não auditada" in p for p in pendentes), pendentes)
            self.assertTrue(any(a.titulo.endswith("sem versão fixa") for a in achados))


if __name__ == "__main__":
    unittest.main()
