"""Regras para saber de quem é a dispensação, sem trocar uma pessoa por outra.

Fica fora da janela para dar para testar sem abrir a tela.
"""

import unicodedata

from database import buscar_paciente, cadastrar_paciente, limpar_documento, preencher_documento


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


def documento_de(paciente):
    return paciente["documento"] or paciente["sus"] or ""


def mesmo_nome(a, b):
    """Compara ignorando maiúsculas, acentos e espaços a mais."""
    def simplificar(nome):
        sem_acento = unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode()
        return " ".join(sem_acento.split()).casefold()
    return simplificar(a) == simplificar(b)


def procurar(nome, doc):
    """Devolve (encontrados, exato).

    Só é exato quando há um único paciente e tudo o que foi digitado bate com ele.
    Fora disso, quem escolhe é a pessoa, na lista.
    """
    numero = limpar_documento(doc)
    encontrados = buscar_paciente(numero) if numero else []
    if not encontrados and nome:
        encontrados = buscar_paciente(nome)
    if len(encontrados) != 1:
        return encontrados, False

    p = encontrados[0]
    nome_bate = not nome or mesmo_nome(nome, p["nome"])
    doc_bate = not numero or numero in (limpar_documento(p["documento"]), limpar_documento(p["sus"]))
    return encontrados, nome_bate and doc_bate


def depois_de_editar(paciente, nome, doc):
    """Diz que nome e documento ficam na tela quando a pessoa edita um paciente carregado.

    Devolve None se nada mudou. Se mudou, o que ainda era do paciente anterior sai.
    """
    nome_igual = mesmo_nome(nome, paciente["nome"])
    doc_igual = limpar_documento(doc) == limpar_documento(documento_de(paciente))
    if nome_igual and doc_igual:
        return None
    # Sem documento no cadastro, a pessoa pode estar só completando: o nome fica.
    if nome_igual and documento_de(paciente):
        nome = ""
    return nome, "" if doc_igual else doc


def cadastrar(nome, doc, confirmar_homonimo):
    """Cadastra um paciente novo e o devolve. Não altera nem duplica um cadastro que já existe."""
    documento, sus = separar_documento(doc)
    donos = buscar_paciente(documento or sus) if documento or sus else []
    if donos:
        raise CadastroRecusado(f"Esse documento já é de {donos[0]['nome']}. Clique em Buscar antes de salvar.")
    if any(mesmo_nome(p["nome"], nome) for p in buscar_paciente(nome)) and not confirmar_homonimo(nome):
        raise CadastroRecusado("Nada foi salvo. Clique em Buscar e escolha o paciente.")
    return {"id": cadastrar_paciente(nome, documento, sus), "nome": nome, "documento": documento, "sus": sus}


def completar_documento(paciente, doc):
    """Põe o documento digitado em um cadastro que estava sem."""
    documento, sus = separar_documento(doc)
    preencher_documento(paciente["id"], documento, sus)
    return {**paciente, "documento": documento, "sus": sus}
