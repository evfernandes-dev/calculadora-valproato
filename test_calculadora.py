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
