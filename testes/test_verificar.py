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


def rodar(pasta: Path) -> tuple[int, str]:
    p = subprocess.run([sys.executable, str(VERIFICADOR), str(pasta), "--sem-ferramentas"],
                       capture_output=True, text=True, timeout=120)
    return p.returncode, p.stdout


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

    def test_projeto_limpo_nao_gera_achados(self):
        escrever(self.dir, "app.py", 'cur.execute("select * from t where id = %s", [uid])\n')
        cod, saida = rodar(self.dir)
        self.assertEqual(cod, 0)
        self.assertIn("ALTA 0 · MÉDIA 0 · BAIXA 0", saida)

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


if __name__ == "__main__":
    unittest.main()
