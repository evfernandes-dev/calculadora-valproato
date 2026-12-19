"""Testes da lógica de dispensação."""

import unittest

from calculadora import COMPRIMIDOS_POR_CAIXA, calcular_mensal


class CalcularMensalTests(unittest.TestCase):
    def test_um_mes_arredonda_para_caixa_fechada(self) -> None:
        resultado = calcular_mensal(1, 60)
        self.assertEqual(resultado["total_caixas"], 2)
        self.assertEqual(resultado["sobra_final"], 40)

    def test_multiplo_exato_nao_deixa_sobra(self) -> None:
        resultado = calcular_mensal(1, 150)
        self.assertEqual(resultado["total_caixas"], 3)
        self.assertEqual(resultado["sobra_final"], 0)

    def test_sobra_de_um_mes_abate_o_seguinte(self) -> None:
        resultado = calcular_mensal(3, 60)
        self.assertEqual(
            resultado["linhas"],
            [
                {"mes": 1, "caixas": 2, "sobra_final": 40},
                {"mes": 2, "caixas": 1, "sobra_final": 30},
                {"mes": 3, "caixas": 1, "sobra_final": 20},
            ],
        )
        self.assertEqual(resultado["total_caixas"], 4)
        self.assertEqual(resultado["sobra_final"], 20)

    def test_sobra_inicial_que_cobre_o_mes_nao_pede_caixa(self) -> None:
        resultado = calcular_mensal(1, 60, sobra_inicial=70)
        self.assertEqual(resultado["total_caixas"], 0)
        self.assertEqual(resultado["sobra_final"], 10)

    def test_sobra_inicial_parcial_reduz_as_caixas(self) -> None:
        resultado = calcular_mensal(1, 60, sobra_inicial=10)
        self.assertEqual(resultado["total_caixas"], 1)
        self.assertEqual(resultado["sobra_final"], 0)

    def test_comprimidos_fecham_a_conta_e_nunca_faltam(self) -> None:
        for meses in range(1, 7):
            for cp_por_mes in (30, 60, 90, 120, 150, 180):
                for sobra_inicial in (0, 10, 49, 50, 75):
                    with self.subTest(meses=meses, cp_por_mes=cp_por_mes, sobra_inicial=sobra_inicial):
                        resultado = calcular_mensal(meses, cp_por_mes, sobra_inicial)
                        recebidos = resultado["total_caixas"] * COMPRIMIDOS_POR_CAIXA
                        self.assertEqual(
                            resultado["sobra_final"],
                            sobra_inicial + recebidos - meses * cp_por_mes,
                        )
                        for linha in resultado["linhas"]:
                            self.assertGreaterEqual(linha["sobra_final"], 0)
                            if linha["caixas"] > 0:
                                self.assertLess(linha["sobra_final"], COMPRIMIDOS_POR_CAIXA)

    def test_uma_linha_por_mes(self) -> None:
        resultado = calcular_mensal(4, 90)
        self.assertEqual(resultado["meses"], 4)
        self.assertEqual([linha["mes"] for linha in resultado["linhas"]], [1, 2, 3, 4])

    def test_recusa_entradas_invalidas(self) -> None:
        for argumentos in ((0, 60), (-1, 60), (1, 0), (1, -30), (1, 60, -1)):
            with self.subTest(argumentos=argumentos):
                with self.assertRaises(ValueError):
                    calcular_mensal(*argumentos)


if __name__ == "__main__":
    unittest.main()
