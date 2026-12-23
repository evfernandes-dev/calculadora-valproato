"""Falha do MySQL tem que aparecer como erro, nunca como resposta vazia."""

import unittest
from unittest.mock import MagicMock, patch

from mysql.connector import Error

import database


class FalhaDoBancoTests(unittest.TestCase):
    def test_falha_nao_vira_sobra_zero_nem_lista_vazia(self) -> None:
        for funcao, valor in ((database.obter_ultima_sobra, 1), (database.buscar_paciente, "Ana")):
            with self.subTest(funcao=funcao.__name__), patch("builtins.print"):
                with patch("database.obter_conexao", side_effect=Error("fora do ar")):
                    with self.assertRaises(database.BancoError):
                        funcao(valor)

    def test_sem_dispensacao_a_sobra_e_zero(self) -> None:
        conexao = MagicMock()
        conexao.cursor.return_value.fetchone.return_value = None
        with patch("database.obter_conexao", return_value=conexao):
            self.assertEqual(database.obter_ultima_sobra(1), 0)


if __name__ == "__main__":
    unittest.main()
