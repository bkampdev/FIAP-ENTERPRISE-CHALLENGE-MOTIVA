import csv
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPOSITORIO = Path(__file__).resolve().parents[1]
VERIFICADOR = Path("scripts/verificacao/validar_integracao.py")


class TestValidacaoIntegrada(unittest.TestCase):
    def setUp(self):
        temporario = tempfile.TemporaryDirectory()
        self.addCleanup(temporario.cleanup)
        self.raiz = Path(temporario.name) / "repositorio"
        self.raiz.mkdir()
        for nome in ("dados", "docs"):
            shutil.copytree(REPOSITORIO / nome, self.raiz / nome)
        for nome in ("README.md", "CONTRIBUTING.md", "repositorio_github.txt"):
            shutil.copy2(REPOSITORIO / nome, self.raiz / nome)
        (self.raiz / VERIFICADOR).parent.mkdir(parents=True)
        shutil.copy2(REPOSITORIO / VERIFICADOR, self.raiz / VERIFICADOR)

    def alterar_evento(self, evento_id, **campos):
        caminho = self.raiz / "dados/historico_simulado.csv"
        with caminho.open(encoding="utf-8", newline="") as arquivo:
            leitor = csv.DictReader(arquivo)
            registros = list(leitor)
        evento = next(registro for registro in registros if registro["evento_id"] == evento_id)
        evento.update(campos)
        with caminho.open("w", encoding="utf-8", newline="") as arquivo:
            escritor = csv.DictWriter(arquivo, fieldnames=leitor.fieldnames)
            escritor.writeheader()
            escritor.writerows(registros)

    def acrescentar_link(self, arquivo, destino):
        with (self.raiz / arquivo).open("a", encoding="utf-8") as documento:
            documento.write(f"\n[Referência de teste]({destino})\n")

    def verificar(self, retorno, *trechos):
        opcoes_python = ["-" + "O" * sys.flags.optimize] if sys.flags.optimize else []
        resultado = subprocess.run(
            [sys.executable, *opcoes_python, str(VERIFICADOR), "--repo-root", ".", "--final"],
            cwd=self.raiz,
            capture_output=True,
            encoding="utf-8",
            timeout=10,
        )
        saida = resultado.stdout + resultado.stderr
        self.assertEqual(resultado.returncode, retorno, saida)
        for trecho in trechos:
            self.assertIn(trecho, saida)

    def registrar_teste_funcional(self, estado):
        self.alterar_evento(
            "CFTV-MAN-0905",
            tipo_evento="inspecao",
            codigo_evento="TESTE_FUNCIONAL_APROVADO",
            descricao="Teste de vídeo aprovado após a recuperação.",
            estado_operacional=estado,
        )

    def test_rejeita_inspecao_sem_estado_operacional(self):
        self.registrar_teste_funcional("")
        self.verificar(1, "[FALHA] CFTV-MAN-0905:", "estado operacional")

    def test_aceita_inspecao_com_estado_operante(self):
        self.registrar_teste_funcional("operante")
        self.verificar(0)

    def test_rejeita_estado_em_alarme_e_manutencao(self):
        for evento_id in ("SAT-ALR-1000", "CFTV-MAN-0905"):
            with self.subTest(evento=evento_id):
                self.alterar_evento(evento_id, estado_operacional="operante")
                self.verificar(1, f"[FALHA] {evento_id}:", "estado")
                self.alterar_evento(evento_id, estado_operacional="")

    def test_rejeita_offset_desconhecido(self):
        self.alterar_evento("PMV-TEL-1000", data_hora="2026-11-30T13:00:00-00:00")
        self.verificar(1, "[FALHA] PMV-TEL-1000:", "offset desconhecido")

    def test_aceita_as_duas_formas_de_utc_conhecido(self):
        for offset in ("Z", "+00:00"):
            with self.subTest(offset=offset):
                self.alterar_evento("PMV-TEL-1000", data_hora=f"2026-11-30T13:00:00{offset}")
                self.verificar(0)

    def test_rejeita_link_para_fora_do_repositorio(self):
        externo = self.raiz.parent / "fora.md"
        externo.write_text("# Fora\n", encoding="utf-8")
        readme = self.raiz / "README.md"
        original = readme.read_text(encoding="utf-8")
        for destino in ("../fora.md", "../fora.md#fora", externo.as_posix()):
            readme.write_text(original, encoding="utf-8")
            self.acrescentar_link("README.md", destino)
            self.verificar(1, "[FALHA] README.md:", destino, "fora do repositório")

    def test_rejeita_link_quebrado_em_contributing(self):
        self.acrescentar_link("CONTRIBUTING.md", "docs/arquivo-ausente.md")
        self.verificar(1, "[FALHA] CONTRIBUTING.md:", "link quebrado", "docs/arquivo-ausente.md")

    def test_aceita_diretorio_interno_e_fragmentos_existentes(self):
        self.acrescentar_link("CONTRIBUTING.md", "docs/pesquisa/")
        self.acrescentar_link("README.md", "docs/pesquisa/dados.md#hist%C3%B3rico")
        self.acrescentar_link("README.md", "#1-equipe-cma")
        self.verificar(0)


if __name__ == "__main__":
    unittest.main()
