# Importações necessárias
from flask import Flask, request, jsonify, render_template, url_for
import mysql.connector
from mysql.connector import Error

# Cria a aplicação Flask
app = Flask(__name__)

# Configuração do Banco de Dados
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '', # Ajuste se você usa senha para o root
    'database': 'barbearia'
}

# --- Funções de Conexão com o DB ---
def get_db_connection():
    """Tenta estabelecer uma conexão com o banco de dados."""
    try:
        conn = mysql.connector.connect(**db_config)
        return conn
    except Error as e:
        print(f"Erro ao conectar ao banco de dados: {e}")
        return None

# --- Rota Principal ("/") ---
# Carrega a página de login
@app.route('/')
def index():
    return render_template('formulario.html')

# --- Rota de Autenticação ("/autenticar") ---
@app.route('/autenticar', methods=['POST'])
def autenticar_usuario():
    nome = request.form.get('nome')
    senha = request.form.get('senha')

    if not nome or not senha:
        return jsonify({'status': 'erro', 'mensagem': 'Nome de usuário e senha são obrigatórios!'}), 400

    conn = get_db_connection()
    if not conn:
        return jsonify({'status': 'erro', 'mensagem': 'Falha na conexão com o banco de dados.'}), 500

    try:
        cursor = conn.cursor()
        query = "SELECT nome FROM usuarios WHERE nome = %s AND senha = %s"
        cursor.execute(query, (nome, senha))
        usuario = cursor.fetchone()

        if usuario:
            # SUCESSO: Retorna um JSON com a URL de redirecionamento
            return jsonify({
                'status': 'sucesso',
                'redirect_url': url_for('menu')
            })
        else:
            # FALHA
            return jsonify({'status': 'erro', 'mensagem': 'Usuário ou senha inválidos.'}), 401

    except Error as e:
        return jsonify({'status': 'erro', 'mensagem': f'Erro no sistema: {e}'}), 500

    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

# --- Rota para a página de menu ---
@app.route('/menu')
def menu():
    return render_template('menu.html')

# --- NOVAS ROTAS PARA AS PÁGINAS DO MENU ---

@app.route('/cadastrar')
def pagina_cadastro():
    # Renderiza a página cadastra.html (o formulário)
    return render_template('cadastra.html')

@app.route('/consultar')
def pagina_consulta():
    # Renderiza a página consultar.html
    return render_template('consultar.html')

@app.route('/alterar')
def pagina_alteracao():
    # Renderiza a página alterar.html
    return render_template('alterar.html')

@app.route('/excluir')
def pagina_exclusao():
    # Renderiza a página excluir.html
    return render_template('excluir.html')

@app.route('/tratamento', methods=['POST'])
def tratamento():
    # Recebe os dados do formulário
    nome = request.form.get('nome')
    email = request.form.get('email')
    cidade = request.form.get('cidade')
    estado = request.form.get('estado')
   
    # VALIDAÇÃO DOS DADOS
    if estado and len(estado) > 20:
        estado = estado[:20]  # Limita a 20 caracteres
   
    mensagem = ""
    tipo_mensagem = ""
    
    conn = get_db_connection()
    if not conn:
        mensagem = "Falha na conexão com o banco de dados ao salvar."
        tipo_mensagem = "erro"
        return render_template('tratamento.html', mensagem=mensagem, tipo_mensagem=tipo_mensagem)
   
    # Tentar inserir no banco de dados
    try:
        cursor = conn.cursor()
       
        # ATENÇÃO: Se o email for repetido (UNIQUE), isso causará um erro
        query = "INSERT INTO clientes (nome, email, cidade, estado) VALUES (%s, %s, %s, %s)"
        cursor.execute(query, (nome, email, cidade, estado))
        conn.commit()
       
        mensagem = "Cliente cadastrado com sucesso!"
        tipo_mensagem = "sucesso"
       
    except Error as e:
        # Erro 1062 é DUPLICATE ENTRY (provavelmente email)
        if e.errno == 1062:
            mensagem = f"Erro: O email '{email}' já está cadastrado no sistema."
        else:
            mensagem = f"Erro ao inserir no banco de dados: {e}"
        tipo_mensagem = "erro"
       
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()
   
    # Renderiza a página de tratamento (feedback)
    return render_template('tratamento.html',
                         nome=nome,
                         email=email,
                         cidade=cidade,
                         estado=estado,
                         mensagem=mensagem,
                         tipo_mensagem=tipo_mensagem)

# --- Ponto de Partida da Aplicação ---
if __name__ == '__main__':
    # Nota: Remova o código de setup do DB daqui se ele estiver rodando a cada vez.
    # Se você removeu, o comando abaixo vai iniciar o servidor Flask.
    app.run(debug=True)
