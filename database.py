import os

import mysql.connector
from mysql.connector import Error

DB_CONFIG = {
    'host': os.environ.get('DB_HOST', 'localhost'),
    'port': int(os.environ.get('DB_PORT', '3306')),
    'user': os.environ.get('DB_USER', 'root'),
    'password': os.environ.get('DB_PASSWORD', ''),
    'database': 'calculadora_valproato'
}

class BancoError(Exception):
    """Falha no MySQL. A tela mostra o erro em vez de seguir com um valor falso."""

def obter_conexao(usar_database=True):
    """Retorna uma conexão com o MySQL. Se usar_database=False, conecta sem especificar o banco (para criação)."""
    config = DB_CONFIG.copy()
    if not usar_database:
        config.pop('database', None)
    return mysql.connector.connect(**config)

def inicializar_banco():
    """Garante que o banco de dados e as tabelas necessárias existem."""
    try:
        # Conecta sem o banco para criá-lo se não existir
        conn = obter_conexao(usar_database=False)
        cursor = conn.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
        cursor.close()
        conn.close()

        # Conecta ao banco criado e cria as tabelas
        conn = obter_conexao(usar_database=True)
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS pacientes (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nome VARCHAR(255) NOT NULL,
                documento VARCHAR(50) DEFAULT NULL,
                sus VARCHAR(50) DEFAULT NULL,
                criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS dispensacoes (
                id INT AUTO_INCREMENT PRIMARY KEY,
                paciente_id INT NOT NULL,
                data_dispensacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                meses INT NOT NULL,
                cp_por_dia INT NOT NULL,
                sobra_inicial INT NOT NULL,
                total_caixas INT NOT NULL,
                sobra_final INT NOT NULL,
                FOREIGN KEY (paciente_id) REFERENCES pacientes(id) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """)

        conn.commit()
        cursor.close()
        conn.close()
        return True
    except Error as e:
        print(f"Erro ao inicializar o banco de dados MySQL: {e}")
        return False

def limpar_documento(texto):
    """Tira ponto, traço e espaço, para o mesmo número digitado de outro jeito ser encontrado."""
    return "".join(c for c in (texto or "") if c not in ".- ")

def buscar_paciente(termo):
    """Busca pacientes por Nome, CPF (documento) ou Cartão SUS.

    Registros antigos têm o mesmo número em documento e sus, então a busca olha os dois campos.
    """
    try:
        conn = obter_conexao(usar_database=True)
        cursor = conn.cursor(dictionary=True)

        query = """
            SELECT id, nome, documento, sus,
                   (SELECT MAX(data_dispensacao) FROM dispensacoes WHERE paciente_id = pacientes.id) AS ultima
            FROM pacientes
            WHERE nome LIKE %s
               OR REPLACE(REPLACE(REPLACE(documento, '.', ''), '-', ''), ' ', '') = %s
               OR REPLACE(REPLACE(REPLACE(sus, '.', ''), '-', ''), ' ', '') = %s
            ORDER BY nome, id
        """
        termo_like = f"%{termo}%"
        numero = limpar_documento(termo)
        cursor.execute(query, (termo_like, numero, numero))
        resultados = cursor.fetchall()

        cursor.close()
        conn.close()
        return resultados
    except Error as e:
        print(f"Erro ao buscar paciente: {e}")
        raise BancoError("a busca falhou") from e

def cadastrar_paciente(nome, documento=None, sus=None):
    """Cadastra um paciente novo e retorna o ID. Nunca altera um cadastro que já existe."""
    try:
        conn = obter_conexao(usar_database=True)
        cursor = conn.cursor()

        cursor.execute("INSERT INTO pacientes (nome, documento, sus) VALUES (%s, %s, %s)", (nome, documento, sus))
        paciente_id = cursor.lastrowid

        conn.commit()
        cursor.close()
        conn.close()
        return paciente_id
    except Error as e:
        print(f"Erro ao cadastrar paciente: {e}")
        raise BancoError("o paciente não foi cadastrado") from e

def preencher_documento(paciente_id, documento=None, sus=None):
    """Grava o documento de quem ainda não tinha. Nunca troca um que já existe."""
    try:
        conn = obter_conexao(usar_database=True)
        cursor = conn.cursor()

        query = """
            UPDATE pacientes SET documento = %s, sus = %s
            WHERE id = %s AND COALESCE(documento, '') = '' AND COALESCE(sus, '') = ''
        """
        cursor.execute(query, (documento, sus, paciente_id))

        conn.commit()
        cursor.close()
        conn.close()
    except Error as e:
        print(f"Erro ao gravar documento: {e}")
        raise BancoError("o documento não foi gravado") from e

def obter_ultima_sobra(paciente_id):
    """Retorna a sobra_final da última dispensação do paciente (0 só quando nunca houve uma)."""
    try:
        conn = obter_conexao(usar_database=True)
        cursor = conn.cursor()

        query = "SELECT sobra_final FROM dispensacoes WHERE paciente_id = %s ORDER BY data_dispensacao DESC LIMIT 1"
        cursor.execute(query, (paciente_id,))
        res = cursor.fetchone()

        cursor.close()
        conn.close()
        return res[0] if res else 0
    except Error as e:
        print(f"Erro ao obter última sobra: {e}")
        raise BancoError("não deu para ler a última sobra") from e

def salvar_dispensacao(paciente_id, meses, cp_por_dia, sobra_inicial, total_caixas, sobra_final):
    """Registra uma nova dispensação no banco de dados."""
    try:
        conn = obter_conexao(usar_database=True)
        cursor = conn.cursor()

        query = """
            INSERT INTO dispensacoes (paciente_id, meses, cp_por_dia, sobra_inicial, total_caixas, sobra_final)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        cursor.execute(query, (paciente_id, meses, cp_por_dia, sobra_inicial, total_caixas, sobra_final))

        conn.commit()
        cursor.close()
        conn.close()
    except Error as e:
        print(f"Erro ao salvar dispensação: {e}")
        raise BancoError("a dispensação não foi salva") from e
