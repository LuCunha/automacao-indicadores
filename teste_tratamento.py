"""Testes: python -m unittest teste_tratamento"""

import tempfile
import unittest
from pathlib import Path

import gerar_fontes
import resumo_email
import tratamento


class Tratamento(unittest.TestCase):
    def test_chave_ignora_zeros_e_maiusculas(self):
        self.assertEqual(tratamento.chave("000123", "pd1"), tratamento.chave("123", "PD1"))

    def test_parceira_sem_unidade(self):
        self.assertEqual(tratamento.normalizar_parceira("ENTREGAS FALCAO LTDA. - (00001)"), "ENTREGAS FALCAO LTDA")

    def test_status(self):
        nota = {"NOTA": "001", "PEDIDO": "PD1", "EMISSAO": "2026-01-05", "VALOR": "10.00",
                "REGIAO": "Sul", "CLIENTE": "X"}
        entrega = {"nota": "1", "pedido": "pd1", "parceira": "A", "prazo": "2026-01-08", "entrega": "2026-01-09"}
        self.assertEqual(tratamento.consolidar([nota], [], [])[0]["status"], "Pendente")
        self.assertEqual(tratamento.consolidar([nota], [entrega], [])[0]["status"], "Atrasado")

    def test_gravacao_protege_o_arquivo_anterior(self):
        with tempfile.TemporaryDirectory() as pasta:
            destino = Path(pasta) / "a.csv"
            tratamento.gravar_seguro([{"x": "1"}] * 10, destino)
            with self.assertRaises(ValueError):
                tratamento.gravar_seguro([{"x": "1"}], destino)
            self.assertEqual(len(tratamento.ler_csv(destino)), 10)

    def test_ciclo_de_ponta_a_ponta(self):
        with tempfile.TemporaryDirectory() as pasta:
            gerar_fontes.gerar(Path(pasta) / "entrada", quantidade=50)
            self.assertEqual(tratamento.executar(pasta), 50)
            resumo_email.executar(pasta)
            self.assertIn("Grupo Nimbora", (Path(pasta) / "saida" / "resumo.html").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
