"""Testa a tela com componentes de mentira: não abre janela nem conecta no MySQL."""

import importlib
import sys
import unittest
from unittest.mock import MagicMock, patch

from database import BancoError

ANA = {"id": 1, "nome": "Ana Teste", "documento": "11122233344", "sus": None, "ultima": None}
BRUNO = {"id": 2, "nome": "Bruno Um", "documento": "22233344455", "sus": None, "ultima": None}
BRUNA = {"id": 3, "nome": "Bruna Dois", "documento": None, "sus": None, "ultima": None}


class Campo:
    """Faz o papel de um CTkEntry."""

    def __init__(self, *_args, **_opcoes) -> None:
        self.texto = ""

    def get(self) -> str:
        return self.texto

    def insert(self, _posicao, texto) -> None:
        self.texto += texto

    def delete(self, _inicio, _fim=None) -> None:
        self.texto = ""

    def grid(self, **_opcoes) -> None: ...

    def bind(self, *_args) -> None: ...


def abrir_app():
    falsos = {"customtkinter": MagicMock(CTkEntry=Campo), "tkinter": MagicMock()}
    sys.modules.pop("app", None)
    with patch.dict(sys.modules, falsos), patch("database.inicializar_banco", return_value=True):
        return importlib.import_module("app")


class TelaTests(unittest.TestCase):
    def setUp(self) -> None:
        self.app = abrir_app()

    def preencher(self, **campos) -> None:
        for nome, texto in campos.items():
            campo = getattr(self.app, f"entry_{nome}")
            campo.delete(0)
            campo.insert(0, texto)

    def aviso(self) -> str:
        return self.app.lbl_status_paciente.configure.call_args.kwargs["text"]

    def buscar(self, *resposta, sobra=0) -> None:
        with patch("pacientes.buscar_paciente", side_effect=resposta):
            with patch.object(self.app, "obter_ultima_sobra", return_value=sobra):
                self.app.buscar_paciente_acao()

    def na_tela(self) -> tuple:
        paciente = self.app.paciente_atual
        campos = (self.app.entry_nome_paciente, self.app.entry_doc_paciente, self.app.entry_sobra)
        return (paciente and paciente["id"], *(campo.get() for campo in campos))

    def test_varios_resultados_nao_carregam_ninguem(self) -> None:
        self.preencher(nome_paciente="Ana Teste")
        self.buscar([ANA], sobra=40)
        self.assertEqual(self.na_tela(), (1, "Ana Teste", "11122233344", "40"))

        self.preencher(nome_paciente="Brun", doc_paciente="")
        with patch.object(self.app, "escolher_paciente") as escolher:
            self.buscar([BRUNA, BRUNO])
        escolher.assert_called_once_with([BRUNA, BRUNO])
        self.assertEqual(self.na_tela(), (None, "Brun", "", ""))

    def test_carregar_troca_todos_os_campos_juntos(self) -> None:
        self.preencher(nome_paciente="Ana Teste")
        self.buscar([ANA], sobra=40)
        with patch.object(self.app, "obter_ultima_sobra", return_value=0):
            self.app.carregar_paciente(BRUNA)
        self.assertEqual(self.na_tela(), (3, "Bruna Dois", "", "0"))

    def test_editar_o_nome_solta_o_paciente_carregado(self) -> None:
        self.preencher(nome_paciente="Ana Teste")
        self.buscar([ANA], sobra=40)
        self.app.ao_editar_paciente()
        self.assertEqual(self.na_tela()[0], 1)

        self.preencher(nome_paciente="Bruno")
        self.app.ao_editar_paciente()
        self.assertEqual(self.na_tela(), (None, "Bruno", "", ""))

    def test_falha_na_busca_mostra_erro_e_apaga_a_sobra_anterior(self) -> None:
        self.preencher(nome_paciente="Ana", sobra="40")
        self.buscar(BancoError("a busca falhou"))
        self.assertIn("ERRO no banco", self.aviso())
        self.assertEqual(self.app.entry_sobra.get(), "")

    def test_valor_mensal_digitado_a_mao_prevalece(self) -> None:
        self.preencher(meses="1", dia="2", sobra="0")
        self.app.preencher_por_mes()
        self.assertEqual(self.app.entry_cp.get(), "60")

        self.preencher(cp="75")
        self.app.preencher_por_mes()  # é o que acontece ao sair do campo "por dia"
        self.assertEqual(self.app.calcular()["total_caixas"], 2)
        self.assertEqual(self.app.entry_cp.get(), "75")

        self.preencher(dia="3")
        self.app.preencher_por_mes()
        self.assertEqual(self.app.entry_cp.get(), "90")

    def test_cpf_e_cartao_sus_vao_para_campos_diferentes(self) -> None:
        for digitado, esperado in (("111.222.333-44", ("11122233344", None)), ("700000000000001", (None, "700000000000001"))):
            with self.subTest(digitado=digitado):
                self.app = abrir_app()
                self.preencher(nome_paciente="Ana", doc_paciente=digitado, meses="1", cp="60", sobra="0")
                with patch.object(self.app, "salvar_ou_atualizar_paciente", return_value=1) as salvar:
                    with patch.object(self.app, "salvar_dispensacao", return_value=True):
                        self.app.salvar_dispensacao_banco()
                self.assertEqual((salvar.call_args.kwargs["documento"], salvar.call_args.kwargs["sus"]), esperado)


if __name__ == "__main__":
    unittest.main()
