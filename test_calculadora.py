import unittest

from calculadora import calcular_mensal


class CalcularMensalTest(unittest.TestCase):
    def test_reaproveita_sobra_entre_meses(self):
        resultado = calcular_mensal(meses=3, cp_por_mes=30)

        esperado = [
            {"mes": 1, "caixas": 1, "sobra_final": 20},
            {"mes": 2, "caixas": 1, "sobra_final": 40},
            {"mes": 3, "caixas": 0, "sobra_final": 10},
        ]
        self.assertEqual(resultado["linhas"], esperado)
        self.assertEqual(resultado["total_caixas"], 2)
        self.assertEqual(resultado["sobra_final"], 10)

    def test_limites_de_caixas_inteiras(self):
        casos = [(49, 1, 1), (50, 1, 0), (51, 2, 49), (100, 2, 0)]
        for quantidade, caixas, sobra in casos:
            with self.subTest(quantidade=quantidade):
                resultado = calcular_mensal(1, quantidade)
                self.assertEqual(resultado["total_caixas"], caixas)
                self.assertEqual(resultado["sobra_final"], sobra)

    def test_sobra_inicial_cobre_exatamente_o_mes(self):
        resultado = calcular_mensal(1, 30, sobra_inicial=30)
        self.assertEqual(resultado["total_caixas"], 0)
        self.assertEqual(resultado["sobra_final"], 0)

    def test_rejeita_entradas_invalidas(self):
        casos = [(0, 1, 0), (-1, 1, 0), (1, 0, 0), (1, -1, 0), (1, 1, -1)]
        for caso in casos:
            with self.subTest(entrada=caso), self.assertRaises(ValueError):
                calcular_mensal(*caso)
