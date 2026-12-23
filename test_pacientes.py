"""Testes das regras de identificação do paciente, com o banco simulado."""

import unittest
from unittest.mock import patch

from pacientes import CadastroRecusado, cadastrar, depois_de_editar, procurar, separar_documento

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
            self.assertEqual(procurar(" aná  TESTE ", ""), ([ANA], True))
            self.assertEqual(procurar("", "111.222.333-44"), ([ANA], True))

    def test_nome_e_documento_de_pessoas_diferentes_pede_escolha(self) -> None:
        with patch("pacientes.buscar_paciente", return_value=[ANA]):
            self.assertEqual(procurar("Bruno", CPF), ([ANA], False))
            self.assertEqual(procurar("Ana Teste", SUS), ([ANA], False))


class EditarTests(unittest.TestCase):
    def test_sem_mudanca_continua_carregado(self) -> None:
        self.assertIsNone(depois_de_editar(ANA, "Ana Teste", "111.222.333-44"))
        self.assertIsNone(depois_de_editar(MARIANA, "Mariana Teste", ""))

    def test_o_que_era_do_paciente_anterior_sai_da_tela(self) -> None:
        self.assertEqual(depois_de_editar(ANA, "Bruno", CPF), ("Bruno", ""))
        self.assertEqual(depois_de_editar(ANA, "Ana Teste", SUS), ("", SUS))

    def test_completar_o_documento_mantem_o_nome(self) -> None:
        self.assertEqual(depois_de_editar(MARIANA, "Mariana Teste", "7"), ("Mariana Teste", "7"))


class CadastrarTests(unittest.TestCase):
    def cadastrar(self, nome, doc, ja_existem, outra_pessoa=False):
        with patch("pacientes.buscar_paciente", return_value=ja_existem):
            with patch("pacientes.cadastrar_paciente", return_value=9) as gravar:
                try:
                    return cadastrar(nome, doc, lambda _nome: outra_pessoa), gravar
                except CadastroRecusado:
                    gravar.assert_not_called()
                    raise

    def test_paciente_novo(self) -> None:
        paciente, gravar = self.cadastrar("Bruno", CPF, [])
        gravar.assert_called_once_with("Bruno", CPF, None)
        self.assertEqual(paciente["id"], 9)

    def test_documento_de_outra_pessoa_nao_renomeia_ninguem(self) -> None:
        with self.assertRaisesRegex(CadastroRecusado, "já é de Ana Teste"):
            self.cadastrar("Bruno", CPF, [ANA], outra_pessoa=True)

    def test_mesmo_nome_so_cadastra_se_a_pessoa_confirmar(self) -> None:
        with self.assertRaises(CadastroRecusado):
            self.cadastrar("mariana teste", "", [MARIANA])
        self.assertEqual(self.cadastrar("mariana teste", "", [MARIANA], outra_pessoa=True)[0]["id"], 9)


if __name__ == "__main__":
    unittest.main()
