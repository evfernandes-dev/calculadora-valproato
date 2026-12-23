"""Falha do MySQL tem que aparecer como erro, nunca como resposta vazia."""

import unittest
from unittest.mock import MagicMock, patch

from mysql.connector import Error

import database


class FalhaDoBancoTests(unittest.TestCase):
    def test_falha_nunca_parece_resposta(self) -> None:
        for funcao, valores in (
            (database.obter_ultima_sobra, (1,)),
            (database.buscar_paciente, ("Ana",)),
            (database.cadastrar_paciente, ("Ana",)),
            (database.preencher_documento, (1, "11122233344")),
            (database.salvar_dispensacao, (1, 1, 2, 0, 2, 40)),
        ):
            with self.subTest(funcao=funcao.__name__), patch("builtins.print"):
                with patch("database.obter_conexao", side_effect=Error("fora do ar")):
                    with self.assertRaises(database.BancoError):
                        funcao(*valores)

    def test_sem_dispensacao_a_sobra_e_zero(self) -> None:
        conexao = MagicMock()
        conexao.cursor.return_value.fetchone.return_value = None
        with patch("database.obter_conexao", return_value=conexao):
            self.assertEqual(database.obter_ultima_sobra(1), 0)

    def test_busca_o_documento_com_ou_sem_pontuacao(self) -> None:
        conexao = MagicMock()
        with patch("database.obter_conexao", return_value=conexao):
            database.buscar_paciente("111.222.333-44")
        _query, valores = conexao.cursor.return_value.execute.call_args.args
        self.assertEqual(valores, ("%111.222.333-44%", "11122233344", "11122233344"))


if __name__ == "__main__":
    unittest.main()
