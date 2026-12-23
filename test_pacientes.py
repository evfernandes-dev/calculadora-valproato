"""Testes das regras de identificação do paciente, com o banco simulado."""

import unittest

from pacientes import CadastroRecusado, separar_documento

CPF = "11122233344"
SUS = "700000000000001"


class DocumentoTests(unittest.TestCase):
    def test_cada_documento_vai_para_o_seu_campo(self) -> None:
        self.assertEqual(separar_documento("111.222.333-44"), (CPF, None))
        self.assertEqual(separar_documento("700 0000 0000 0001"), (None, SUS))
        self.assertEqual(separar_documento("  "), (None, None))

    def test_recusa_documento_com_tamanho_errado(self) -> None:
        for texto in ("1112223334", "1112223334455", "1112223334a"):
            with self.subTest(texto=texto), self.assertRaises(CadastroRecusado):
                separar_documento(texto)


if __name__ == "__main__":
    unittest.main()
