"""Regras para saber de quem é a dispensação, sem trocar uma pessoa por outra.

Fica fora da janela para dar para testar sem abrir a tela.
"""

from database import limpar_documento


class CadastroRecusado(Exception):
    """Não dá para salvar com o que foi digitado. O texto do erro vai para a tela."""


def separar_documento(texto):
    """Devolve (cpf, sus). CPF tem 11 dígitos e Cartão SUS tem 15."""
    numero = limpar_documento(texto)
    if not numero:
        return None, None
    if numero.isdigit() and len(numero) == 11:
        return numero, None
    if numero.isdigit() and len(numero) == 15:
        return None, numero
    raise CadastroRecusado("Documento inválido: CPF tem 11 dígitos e Cartão SUS tem 15.")
