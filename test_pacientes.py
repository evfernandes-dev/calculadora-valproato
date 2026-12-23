"""Testes das regras de identificação do paciente, com o banco simulado."""

import unittest
from unittest.mock import patch

from pacientes import CadastroRecusado, procurar, separar_documento

CPF = "11122233344"
SUS = "700000000000001"

ANA = {"id": 1, "nome": "Ana Teste", "documento": CPF, "sus": CPF, "ultima": None}
MARIANA = {"id": 2, "nome": "Mariana Teste", "documento": None, "sus": None, "ultima": None}


class DocumentoTests(unittest.TestCase):
    def test_cada_documento_vai_para_o_seu_campo(self) -> None:
        self.assertEqual(separar_documento("111.222.333-44"), (CPF, None))
        self.assertEqual(separar_documento("700 0000 0000 0001"), (None, SUS))
        self.assertEqual(separar_documento("  "), (None, None))

    def test_recusa_documento_com_tamanho_errado(self) -> None:
        for texto in ("1112223334", "1112223334455", "1112223334a"):
            with self.subTest(texto=texto), self.assertRaises(CadastroRecusado):
                separar_documento(texto)


class ProcurarTests(unittest.TestCase):
    def procurar(self, nome, doc, **respostas):
        """`respostas` diz o que o banco devolve para cada termo buscado."""
        with patch("pacientes.buscar_paciente", side_effect=lambda termo: respostas.get(termo, [])):
            return procurar(nome, doc)

    def test_varios_resultados_nunca_escolhem_sozinhos(self) -> None:
        encontrados, exato = self.procurar("Ana", "", Ana=[ANA, MARIANA])
        self.assertEqual(encontrados, [ANA, MARIANA])
        self.assertFalse(exato)

    def test_nome_pela_metade_pede_confirmacao_mesmo_com_um_resultado(self) -> None:
        self.assertEqual(self.procurar("ana", "", ana=[MARIANA]), ([MARIANA], False))

    def test_carrega_direto_pelo_nome_completo_ou_pelo_documento(self) -> None:
        with patch("pacientes.buscar_paciente", return_value=[ANA]):
            self.assertEqual(procurar(" ana  TESTE ", ""), ([ANA], True))
            self.assertEqual(procurar("", "111.222.333-44"), ([ANA], True))

    def test_nome_e_documento_de_pessoas_diferentes_pede_escolha(self) -> None:
        with patch("pacientes.buscar_paciente", return_value=[ANA]):
            self.assertEqual(procurar("Bruno", CPF), ([ANA], False))
            self.assertEqual(procurar("Ana Teste", SUS), ([ANA], False))


if __name__ == "__main__":
    unittest.main()
