"""Testa a tela com componentes de mentira: não abre janela nem conecta no MySQL."""

import importlib
import sys
import unittest
from unittest.mock import MagicMock, patch

from database import BancoError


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

    def test_falha_na_busca_mostra_erro_e_apaga_a_sobra_anterior(self) -> None:
        self.preencher(nome_paciente="Ana", sobra="40")
        with patch.object(self.app, "buscar_paciente", side_effect=BancoError("a busca falhou")):
            self.app.buscar_paciente_acao()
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


if __name__ == "__main__":
    unittest.main()
