from flask import (

    Flask,

    render_template,

    request,

    session,

    redirect,

    url_for,

    jsonify,

    flash

)



import mysql.connector

import os

import re



from mysql.connector import Error



from werkzeug.security import (

    generate_password_hash,

    check_password_hash

)





# =========================================================

# CONFIGURAÇÃO

# =========================================================



app = Flask(

    __name__,

    template_folder="templates",

    static_folder="static"

)



app.secret_key = os.getenv("SECRET_KEY", "truck_parts_chave")





def normalizar_imagem_produto(valor):

    """Padroniza o caminho da imagem do produto para uso em static."""

    if not valor:

        return "imagens/images.webp"



    caminho = str(valor).strip().replace("\\\\", "/").lstrip("/")



    if caminho.startswith("static/"):

        caminho = caminho.replace("static/", "", 1)



    if caminho.startswith("http://") or caminho.startswith("https://"):

        return caminho



    if not caminho.startswith("imagens/"):

        caminho = f"imagens/{caminho}"



    caminho_real = caminho

    nome_arquivo = os.path.basename(caminho)

    nome_sem_ext = os.path.splitext(nome_arquivo)[0]

    extensao = os.path.splitext(nome_arquivo)[1].lower()



    if extensao and extensao not in {".webp", ".png", ".jpg", ".jpeg"}:

        return caminho



    if extensao and extensao != ".webp":

        caminho_real = caminho.replace(nome_arquivo, f"{nome_sem_ext}.webp")



    if os.path.exists(os.path.join(app.static_folder, caminho_real)):

        return caminho_real



    if os.path.exists(os.path.join(app.static_folder, caminho)):

        return caminho



    if os.path.splitext(caminho)[1].lower() == "":

        caminho_sem_ext = caminho

        for extensao_candidata in (".webp", ".png", ".jpg", ".jpeg"):

            caminho_candidato = f"{caminho_sem_ext}{extensao_candidata}"

            if os.path.exists(os.path.join(app.static_folder, caminho_candidato)):

                return caminho_candidato



    return caminho_real if os.path.exists(os.path.join(app.static_folder, caminho_real)) else "imagens/images.webp"





# =========================================================

# CONEXÃO COM MYSQL

# =========================================================


def conectar_banco():
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "127.0.0.1"),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", "senai105"),
        database=os.getenv("MYSQL_DATABASE", "DB_truck_prts"),
        auth_plugin="mysql_native_password"
    )




def fechar_banco(conexao, cursor):



    if cursor:

        cursor.close()



    if conexao:

        conexao.close()





# =========================================================

# USUÁRIO LOGADO

# =========================================================



@app.context_processor

def injetar_usuario():



    return {

        "logado": "usuario_id" in session,

        "usuario_nome": session.get("usuario_nome")

    }





# =========================================================

# PÁGINA INICIAL

# =========================================================



@app.route("/")

def land():



    return render_template("land.html")





# =========================================================

# CADASTRO - PÁGINA

# =========================================================



@app.route("/cadastro")

def cadastro():



    return render_template("cadastro.html")





@app.route("/editar-perfil", methods=["GET", "POST"])

def editar_perfil():

    if "usuario_id" not in session:

        return redirect(url_for("login"))



    conexao = None

    cursor = None

    erro = None

    id_usuario = session["usuario_id"]



    try:

        conexao = conectar_banco()

        cursor = conexao.cursor(dictionary=True)



        if request.method == "POST":

            nome = request.form.get("nome", "").strip()

            data_nascimento = request.form.get("data_nascimento", "").strip() or None

            telefone = "".join(filter(str.isdigit, request.form.get("telefone", "")))

            email = request.form.get("email", "").strip().lower()

            cep = "".join(filter(str.isdigit, request.form.get("cep", "")))

            logradouro = request.form.get("logradouro", "").strip()

            numero = request.form.get("numero", "").strip()

            bairro = request.form.get("bairro", "").strip()

            cidade = request.form.get("cidade", "").strip()

            uf = request.form.get("uf", "").strip().upper()

            complemento = request.form.get("complemento", "").strip() or None

            tipo_cadastro = request.form.get("tipo_cadastro", "").strip()

            interesses = ", ".join(request.form.getlist("interesses"))



            if not nome or not email or not numero or not tipo_cadastro:

                erro = "Preencha todos os campos obrigatórios."

            elif len(telefone) not in (10, 11):

                erro = "Informe um telefone válido com DDD."

            elif len(cep) != 8:

                erro = "Informe um CEP válido com 8 números."

            else:

                cursor.execute(

                    "SELECT id_usuario FROM USUARIO WHERE email = %s AND id_usuario <> %s",

                    (email, id_usuario)

                )

                if cursor.fetchone():

                    erro = "Este e-mail já está sendo usado por outra conta."

                else:

                    cursor.execute(

                        "SELECT id_usuario FROM USUARIO WHERE telefone = %s AND id_usuario <> %s",

                        (telefone, id_usuario)

                    )

                    if cursor.fetchone():

                        erro = "Este telefone já está sendo usado por outra conta."



            if not erro:

                cursor.execute(

                    "SELECT id_endereco FROM USUARIO WHERE id_usuario = %s",

                    (id_usuario,)

                )

                relacao = cursor.fetchone()

                if not relacao:

                    erro = "Não foi possível localizar os dados desta conta."

                else:

                    cursor.execute(

                        "UPDATE ENDERECO SET cep = %s, logradouro = %s, numero = %s, complemento = %s, bairro = %s, cidade = %s, uf = %s WHERE id_endereco = %s",

                        (cep, logradouro, numero, complemento, bairro, cidade, uf, relacao["id_endereco"])

                    )

                    cursor.execute(

                        """UPDATE USUARIO

                           SET nome = %s, data_nascimento = %s, telefone = %s,

                               email = %s, tipo_cadastro = %s, interesses = %s

                           WHERE id_usuario = %s""",

                        (nome, data_nascimento, telefone, email, tipo_cadastro, interesses, id_usuario)

                    )

                    conexao.commit()

                    session["usuario_nome"] = nome

                    return redirect(url_for("editar_perfil", atualizado="1"))



        cursor.execute(

            """SELECT u.id_usuario, u.id_endereco, u.nome, u.data_nascimento,

                      u.cpf, u.telefone, u.email, u.tipo_cadastro, u.interesses,

                      e.cep, e.logradouro, e.numero, e.complemento, e.bairro, e.cidade, e.uf

               FROM USUARIO u

               LEFT JOIN ENDERECO e ON e.id_endereco = u.id_endereco

               WHERE u.id_usuario = %s""",

            (id_usuario,)

        )

        usuario = cursor.fetchone()

        if not usuario:

            session.clear()

            return redirect(url_for("login"))



        if usuario.get("data_nascimento"):

            usuario["data_nascimento"] = usuario["data_nascimento"].strftime("%Y-%m-%d")



        return render_template("editar_perfil.html", usuario=usuario, erro=erro)



    except Error:

        if conexao:

            conexao.rollback()

        return render_template(

            "editar_perfil.html",

            usuario={"nome": session.get("usuario_nome", ""), "interesses": ""},

            erro="Não foi possível salvar ou carregar seus dados. Confira a conexão com o banco e tente novamente."

        ), 500

    finally:

        fechar_banco(conexao, cursor)





# =========================================================

# CADASTRO - PROCESSAMENTO

# =========================================================


@app.route("/cadastrar", methods=["POST"])
def fazer_cadastro():

    dados_formulario = request.form.to_dict(flat=True)
    interesses_selecionados = request.form.getlist("interesses")

    dados_formulario.pop("senha", None)
    dados_formulario.pop("confirmar_senha", None)

    def erro_cadastro(mensagem, campo):
        flash(mensagem, "erro")
        return render_template(
            "cadastro.html",
            dados=dados_formulario,
            interesses_selecionados=interesses_selecionados,
            campo_erro=campo
        )

    # DADOS DO USUÁRIO
    nome = request.form.get("nome", "").strip()
    data_nascimento = request.form.get("data_nascimento", "").strip()
    cpf_original = request.form.get("cpf", "").strip()
    telefone_original = request.form.get("telefone", "").strip()
    email = request.form.get("email", "").strip().lower()
    senha = request.form.get("senha", "")
    confirmar_senha = request.form.get("confirmar_senha", "")
    tipo_cadastro = request.form.get("tipo_cadastro", "").strip()

    # DADOS DO ENDEREÇO
    cep_original = request.form.get("cep", "").strip()
    logradouro = request.form.get("logradouro", "").strip()
    numero = request.form.get("numero", "").strip()
    complemento = request.form.get("complemento", "").strip()
    bairro = request.form.get("bairro", "").strip()
    cidade = request.form.get("cidade", "").strip()
    uf = request.form.get("uf", "").strip().upper()

    interesses_texto = ", ".join(interesses_selecionados)

    # VALIDAÇÕES
    if not nome:
        return erro_cadastro("Informe o nome.", "nome")

    if not data_nascimento:
        return erro_cadastro("Informe a data de nascimento.", "data_nascimento")

    if not cpf_original:
        return erro_cadastro("Informe o CPF.", "cpf")

    if not telefone_original:
        return erro_cadastro("Informe o telefone.", "telefone")

    if not email:
        return erro_cadastro("Informe o e-mail.", "email")

    if not cep_original:
        return erro_cadastro("Informe o CEP.", "cep")

    if not logradouro:
        return erro_cadastro("Informe o logradouro.", "logradouro")

    if not numero:
        return erro_cadastro("Informe o número.", "numero")

    if not bairro:
        return erro_cadastro("Informe o bairro.", "bairro")

    if not cidade:
        return erro_cadastro("Informe a cidade.", "cidade")

    if len(uf) != 2:
        return erro_cadastro("Informe uma UF válida.", "uf")

    if not tipo_cadastro:
        return erro_cadastro("Selecione o tipo de cadastro.", "tipo_cadastro")

    if not senha:
        return erro_cadastro("Informe a senha.", "senha")

    if senha != confirmar_senha:
        return erro_cadastro("As senhas não coincidem.", "confirmar_senha")

    if len(senha) < 6:
        return erro_cadastro("A senha deve possuir pelo menos 6 caracteres.", "senha")

    cpf = "".join(filter(str.isdigit, cpf_original))
    telefone = "".join(filter(str.isdigit, telefone_original))
    cep = "".join(filter(str.isdigit, cep_original))

    if len(cpf) != 11:
        return erro_cadastro("CPF inválido.", "cpf")

    if len(telefone) not in (10, 11):
        return erro_cadastro("Telefone inválido.", "telefone")

    if len(cep) != 8:
        return erro_cadastro("CEP inválido.", "cep")

    senha_hash = generate_password_hash(senha)

    conexao = None
    cursor = None

    try:
        conexao = conectar_banco()
        cursor = conexao.cursor()

        # VERIFICAR E-MAIL
        cursor.execute(
            "SELECT id_usuario FROM USUARIO WHERE email = %s",
            (email,)
        )

        if cursor.fetchone():
            return erro_cadastro("Este e-mail já está cadastrado.", "email")

        # VERIFICAR CPF
        cursor.execute(
            "SELECT id_usuario FROM USUARIO WHERE cpf = %s",
            (cpf,)
        )

        if cursor.fetchone():
            return erro_cadastro("Este CPF já está cadastrado.", "cpf")

        # VERIFICAR TELEFONE
        cursor.execute(
            "SELECT id_usuario FROM USUARIO WHERE telefone = %s",
            (telefone,)
        )

        if cursor.fetchone():
            return erro_cadastro("Este telefone já está cadastrado.", "telefone")

        # 1. CADASTRAR ENDEREÇO
        cursor.execute(
            """
            INSERT INTO ENDERECO
            (cep, logradouro, numero, complemento, bairro, cidade, uf)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (
                cep, logradouro, numero,
                complemento if complemento else None,
                bairro, cidade, uf
            )
        )
        id_endereco = cursor.lastrowid

        # 2. CADASTRAR USUÁRIO VINCULADO AO ENDEREÇO
        cursor.execute(
            """
            INSERT INTO USUARIO
            (
                id_endereco, nome, data_nascimento, cpf, telefone,
                email, senha, tipo_cadastro, interesses
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                id_endereco, nome, data_nascimento, cpf, telefone,
                email, senha_hash, tipo_cadastro, interesses_texto
            )
        )

        conexao.commit()

        flash(
            "Cadastro realizado com sucesso! Faça login para continuar.",
            "sucesso"
        )

        return redirect(url_for("login"))

    except Error as erro:

        if conexao:
            conexao.rollback()

        return render_template(
            "cadastro.html",
            dados=dados_formulario,
            interesses_selecionados=interesses_selecionados,
            campo_erro=None,
            erro_banco=f"Erro ao realizar cadastro: {erro}"
        ), 500

    finally:
        fechar_banco(conexao, cursor)


@app.route("/login", methods=["GET"])

def login():



    if "usuario_id" in session:

        return redirect(url_for("land"))



    return render_template("login.html")





@app.route("/login", methods=["POST"])

def fazer_login():



    email = request.form.get("email", "").strip().lower()

    senha = request.form.get("senha", "")



    conexao = None

    cursor = None



    try:



        conexao = conectar_banco()

        cursor = conexao.cursor(dictionary=True)



        cursor.execute(

            """

            SELECT id_usuario, nome, senha

            FROM USUARIO

            WHERE email = %s

            """,

            (email,)

        )



        usuario = cursor.fetchone()



    except Error:
        app.logger.exception("Erro ao realizar login")
        flash("Não foi possível acessar o banco de dados.", "erro")
        return render_template("login.html", campo_erro=True), 500



    finally:



        fechar_banco(conexao, cursor)



    if usuario is None or not check_password_hash(usuario["senha"], senha):
        flash("E-mail ou senha incorretos.", "erro")
        return render_template("login.html", campo_erro=True)



    session.clear()

    session["usuario_id"] = usuario["id_usuario"]

    session["usuario_nome"] = usuario["nome"]



    return redirect(url_for("land"))





# =========================================================

# LOGOUT

# =========================================================



@app.route("/logout")

def logout():



    session.clear()



    return redirect(url_for("land"))





# =========================================================

# CATÁLOGO

# =========================================================



@app.route("/catalogo")

def catalogo():



    pesquisa = request.args.get("q", "").strip()

    categoria = request.args.get("categoria", "").strip()



    conexao = None

    cursor = None



    try:



        conexao = conectar_banco()

        cursor = conexao.cursor(dictionary=True)



        sql = """

            SELECT

                id_produto,

                descricao_prod,

                preco_prod,

                marca_produto,

                modelo_scania,

                categoria,

                imagem,

                estoque



            FROM PRODUTO



            WHERE 1 = 1

        """



        valores = []



        if pesquisa:



            sql += """

                AND

                (

                    descricao_prod LIKE %s

                    OR marca_produto LIKE %s

                    OR categoria LIKE %s

                )

            """


            termo = f"%{pesquisa}%"

            valores.extend([termo, termo, termo])



        if categoria and categoria.lower() != "todos":



            sql += """

                AND LOWER(categoria) COLLATE utf8mb4_general_ci

                    = LOWER(%s) COLLATE utf8mb4_general_ci

            """


            valores.append(categoria)



        sql += " ORDER BY id_produto ASC"



        cursor.execute(sql, valores)



        products = cursor.fetchall()

        products = [

            {**produto, "imagem": normalizar_imagem_produto(produto.get("imagem"))}

            for produto in products

        ]



    except Error as erro:



        return f"Erro ao carregar catálogo: {erro}"



    finally:



        fechar_banco(conexao, cursor)



    return render_template(

        "catalogo.html",

        products=products,

        pesquisa=pesquisa,

        categoria=categoria

    )





# =========================================================

# CARRINHO - CONFIGURAÇÃO E AUXILIARES

# =========================================================



STATUS_ABERTO = "aberto"





def obter_carrinho_aberto(cursor, id_usuario, criar=False):



    # Garante estritamente que o ID do utilizador existe no banco

    cursor.execute(

        "SELECT id_usuario FROM USUARIO WHERE id_usuario = %s FOR UPDATE",

        (id_usuario,)

    )

    if cursor.fetchone() is None:

        return None



    cursor.execute(

        """

        SELECT id_carrinho

        FROM CARRINHO

        WHERE id_usuario = %s

        AND s_carrinho = %s

        ORDER BY id_carrinho DESC

        LIMIT 1

        FOR UPDATE

        """,

        (id_usuario, STATUS_ABERTO)

    )



    linha = cursor.fetchone()



    if linha:

        return linha["id_carrinho"]



    if not criar:

        return None



    cursor.execute(

        """

        INSERT INTO CARRINHO

        (

            id_usuario,

            quantidade,

            sub,

            s_carrinho

        )

        VALUES (%s, 0, 0.00, %s)

        """,

        (id_usuario, STATUS_ABERTO)

    )



    return cursor.lastrowid





def atualizar_totais_carrinho(cursor, id_carrinho):



    cursor.execute(

        """

        UPDATE CARRINHO



        SET

            quantidade = (

                SELECT COALESCE(SUM(i.quantidade), 0)

                FROM ITEM_CARRINHO i

                WHERE i.id_carrinho = %s

            ),

            sub = (

                SELECT COALESCE(SUM(i.quantidade * i.preco_unitario), 0)

                FROM ITEM_CARRINHO i

                WHERE i.id_carrinho = %s

            )



        WHERE id_carrinho = %s

        """,

        (id_carrinho, id_carrinho, id_carrinho)

    )





def ajustar_estoque_produto(cursor, product_id, delta):

    cursor.execute(

        """

        UPDATE PRODUTO

        SET estoque = GREATEST(estoque + %s, 0)

        WHERE id_produto = %s

        """,

        (delta, product_id)

    )





# =========================================================

# ADICIONAR AO CARRINHO

# =========================================================



@app.route("/add_to_cart/<int:product_id>", methods=["POST"])

def add_to_cart(product_id):



    if "usuario_id" not in session:

        if request.headers.get("X-Requested-With") == "XMLHttpRequest" or request.is_json:

            return jsonify({"success": False, "message": "Você precisa estar logado."}), 401

        return redirect(url_for("login"))



    id_usuario = int(session["usuario_id"])



    quantidade = 1

    if request.is_json:

        dados = request.get_json(silent=True) or {}

        quantidade = dados.get("quantidade", 1)

    elif request.form.get("quantidade") is not None:

        quantidade = request.form.get("quantidade", 1)

    elif request.args.get("quantidade") is not None:

        quantidade = request.args.get("quantidade", 1)



    try:

        quantidade = int(quantidade)

    except (TypeError, ValueError):

        if request.headers.get("X-Requested-With") == "XMLHttpRequest" or request.is_json:

            return jsonify({"success": False, "message": "Quantidade inválida."}), 400

        return redirect(url_for("carrinho", erro="Quantidade inválida."))



    if quantidade < 1:

        if request.headers.get("X-Requested-With") == "XMLHttpRequest" or request.is_json:

            return jsonify({"success": False, "message": "Quantidade mínima é 1."}), 400

        return redirect(url_for("carrinho", erro="Quantidade mínima é 1."))



    conexao = None

    cursor = None



    try:



        conexao = conectar_banco()

        cursor = conexao.cursor(dictionary=True)



        cursor.execute(

            """

            SELECT id_produto, preco_prod, estoque

            FROM PRODUTO

            WHERE id_produto = %s

            """,

            (product_id,)

        )



        produto = cursor.fetchone()



        if produto is None:

            if request.headers.get("X-Requested-With") == "XMLHttpRequest" or request.is_json:

                return jsonify({"success": False, "message": "Produto não encontrado."}), 404

            return redirect(url_for("carrinho", erro="Produto não encontrado."))



        if produto["estoque"] <= 0:

            if request.headers.get("X-Requested-With") == "XMLHttpRequest" or request.is_json:

                return jsonify({"success": False, "message": "Produto sem estoque no momento."}), 400

            return redirect(url_for("carrinho", erro="Produto sem estoque no momento."))



        if quantidade > produto["estoque"]:

            mensagem = "Quantidade indisponível no estoque atual."

            if request.headers.get("X-Requested-With") == "XMLHttpRequest" or request.is_json:

                return jsonify({"success": False, "message": mensagem}), 400

            return redirect(url_for("carrinho", erro=mensagem))



        id_carrinho = obter_carrinho_aberto(

            cursor,

            id_usuario,

            criar=True

        )



        if not id_carrinho:

            session.clear()

            if request.headers.get("X-Requested-With") == "XMLHttpRequest" or request.is_json:

                return jsonify({"success": False, "message": "Sessão inválida."}), 401

            return redirect(url_for("login"))



        cursor.execute(

            """

            SELECT quantidade

            FROM ITEM_CARRINHO

            WHERE id_carrinho = %s

            AND id_produto = %s

            """,

            (id_carrinho, product_id)

        )



        item = cursor.fetchone()

        quantidade_atual = item["quantidade"] if item else 0

        quantidade_total = quantidade_atual + quantidade




        if item:

            cursor.execute(

                """

                UPDATE ITEM_CARRINHO

                SET

                    quantidade = %s,

                    preco_unitario = %s

                WHERE id_carrinho = %s

                AND id_produto = %s

                """,

                (

                    quantidade_total,

                    produto["preco_prod"],

                    id_carrinho,

                    product_id

                )

            )



        else:

            cursor.execute(

                """

                INSERT INTO ITEM_CARRINHO

                (

                    id_carrinho,

                    id_produto,

                    quantidade,

                    preco_unitario

                )

                VALUES (%s, %s, %s, %s)

                """,

                (

                    id_carrinho,

                    product_id,

                    quantidade,

                    produto["preco_prod"]

                )

            )



        ajustar_estoque_produto(cursor, product_id, -quantidade)

        atualizar_totais_carrinho(cursor, id_carrinho)



        conexao.commit()



    except Error:



        if conexao:

            conexao.rollback()



        if request.headers.get("X-Requested-With") == "XMLHttpRequest" or request.is_json:

            return jsonify({"success": False, "message": "Não foi possível adicionar o produto ao carrinho."}), 500

        return "Não foi possível adicionar o produto ao carrinho. Tente novamente."



    finally:



        fechar_banco(conexao, cursor)



    if request.headers.get("X-Requested-With") == "XMLHttpRequest" or request.is_json:

        return jsonify({"success": True, "message": "Produto adicionado ao carrinho!"})



    return redirect(url_for("carrinho"))





# =========================================================

# CARRINHO - VER PÁGINA

# =========================================================



@app.route("/carrinho")

def carrinho():



    if "usuario_id" not in session:

        return redirect(url_for("login"))



    erro = request.args.get("erro")

    id_usuario = int(session["usuario_id"])



    conexao = None

    cursor = None



    try:



        conexao = conectar_banco()

        cursor = conexao.cursor(dictionary=True)



        id_carrinho = obter_carrinho_aberto(cursor, id_usuario, criar=False)



        items = []

        total = 0.0



        if id_carrinho:



            cursor.execute(

                """

                SELECT

                    i.id_carrinho,

                    i.id_produto,

                    i.quantidade,

                    i.preco_unitario,

                    i.quantidade * i.preco_unitario AS subtotal,



                    p.descricao_prod,

                    p.marca_produto,

                    p.categoria,

                    p.imagem,

                    p.estoque



                FROM ITEM_CARRINHO i



                INNER JOIN PRODUTO p

                    ON p.id_produto = i.id_produto



                WHERE i.id_carrinho = %s



                ORDER BY i.id_produto

                """,

                (id_carrinho,)

            )



            items = cursor.fetchall()

            items = [

                {**item, "imagem": normalizar_imagem_produto(item.get("imagem"))}

                for item in items

            ]



            total = sum(float(item["subtotal"]) for item in items)



    except Error:



        return "Não foi possível carregar o carrinho. Tente novamente."



    finally:



        fechar_banco(conexao, cursor)



    return render_template(

        "carrinho.html",

        items=items,

        total=total,

        erro=erro

    )





# =========================================================

# FINALIZAR COMPRA

# =========================================================



def garantir_tabela_cartao(cursor):
    """Garante a estrutura de cartões compatível com CARTAO_CRED."""
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS CARTAO_CRED (
            id_cartao INT AUTO_INCREMENT PRIMARY KEY,
            id_usuario INT NOT NULL,
            titular_cartao VARCHAR(100) NOT NULL,
            final_cartao CHAR(4) NOT NULL,
            validade_cartao CHAR(5) NOT NULL,
            CONSTRAINT fk_cartao_usuario
                FOREIGN KEY (id_usuario) REFERENCES USUARIO(id_usuario)
                ON UPDATE CASCADE ON DELETE CASCADE
        )
    """)


def buscar_endereco_usuario(cursor, id_usuario):
    cursor.execute("""
        SELECT
            e.id_endereco, e.cep, e.logradouro, e.numero,
            e.complemento, e.bairro, e.cidade, e.uf
        FROM USUARIO u
        INNER JOIN ENDERECO e ON e.id_endereco = u.id_endereco
        WHERE u.id_usuario = %s
        LIMIT 1
    """, (id_usuario,))
    return cursor.fetchone()


@app.route("/finalizar_compra", methods=["GET", "POST"])
def finalizar_compra():

    if "usuario_id" not in session:
        return redirect(url_for("login"))

    id_usuario = int(session["usuario_id"])

    conexao = None
    cursor = None

    try:
        conexao = conectar_banco()
        cursor = conexao.cursor(dictionary=True)

        garantir_tabela_cartao(cursor)

        # Busca o endereço que foi informado no cadastro.
        endereco = buscar_endereco_usuario(cursor, id_usuario)

        if request.method == "POST":

            opcao_endereco = request.form.get("opcao_endereco", "cadastrado")

            if opcao_endereco == "novo":
                novo_cep = "".join(filter(str.isdigit, request.form.get("novo_cep", "")))
                novo_numero = request.form.get("novo_numero", "").strip()
                novo_logradouro = request.form.get("novo_logradouro", "").strip()
                novo_complemento = request.form.get("novo_complemento", "").strip() or None
                novo_bairro = request.form.get("novo_bairro", "").strip()
                novo_cidade = request.form.get("novo_cidade", "").strip()
                novo_uf = request.form.get("novo_uf", "").strip().upper()

                if (
                    len(novo_cep) != 8
                    or not novo_numero
                    or not novo_logradouro
                    or not novo_bairro
                    or not novo_cidade
                    or len(novo_uf) != 2
                ):
                    flash("Preencha corretamente os dados do novo endereço.", "erro")
                    return redirect(url_for("finalizar_compra"))

                cursor.execute("""
                    INSERT INTO ENDERECO (
                        cep,
                        logradouro,
                        numero,
                        complemento,
                        bairro,
                        cidade,
                        uf
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, (
                    novo_cep,
                    novo_logradouro,
                    novo_numero,
                    novo_complemento,
                    novo_bairro,
                    novo_cidade,
                    novo_uf
                ))

                novo_id_endereco = cursor.lastrowid

                cursor.execute("""
                    UPDATE USUARIO
                    SET id_endereco = %s
                    WHERE id_usuario = %s
                """, (novo_id_endereco, id_usuario))

                endereco = buscar_endereco_usuario(cursor, id_usuario)

            if not endereco:
                flash(
                    "Cadastre um endereço antes de finalizar a compra.",
                    "erro"
                )
                return redirect(url_for("finalizar_compra"))

            pagamento = request.form.get("pagamento", "")
            tipo_cartao = request.form.get("opcao_cartao", "novo")

            if pagamento not in ("pix", "boleto", "cartao"):
                flash("Selecione uma forma de pagamento válida.", "erro")
                return redirect(url_for("finalizar_compra"))

            if pagamento == "cartao":

                if tipo_cartao == "cadastrado":

                    # Confere se o cartão realmente pertence ao usuário logado.
                    try:
                        id_cartao = int(request.form.get("cartao_cadastrado", ""))
                    except (ValueError, TypeError):
                        id_cartao = 0

                    cursor.execute("""
                        SELECT id_cartao
                        FROM CARTAO_CRED
                        WHERE id_cartao = %s
                        AND id_usuario = %s
                    """, (id_cartao, id_usuario))

                    cartao = cursor.fetchone()

                    if not cartao:
                        flash("Selecione um cartão válido.", "erro")
                        return redirect(url_for("finalizar_compra"))

                else:
                    nome_cartao = request.form.get(
                        "nome_cartao", ""
                    ).strip()

                    numero_cartao = re.sub(
                        r"\D", "",
                        request.form.get("numero_cartao", "")
                    )

                    validade = request.form.get(
                        "validade", ""
                    ).strip()

                    codigo = re.sub(
                        r"\D", "",
                        request.form.get("codigo", "")
                    )

                    if not nome_cartao:
                        flash("Informe o nome do titular do cartão.", "erro")
                        return redirect(url_for("finalizar_compra"))

                    if not 13 <= len(numero_cartao) <= 19:
                        flash("Informe um número de cartão válido.", "erro")
                        return redirect(url_for("finalizar_compra"))

                    if not re.match(r"^(0[1-9]|1[0-2])/\d{2}$", validade):
                        flash("Informe a validade no formato MM/AA.", "erro")
                        return redirect(url_for("finalizar_compra"))

                    if len(codigo) not in (3, 4):
                        flash("Informe um código de segurança válido.", "erro")
                        return redirect(url_for("finalizar_compra"))

                    # O usuário pode escolher salvar o cartão.
                    salvar_cartao = request.form.get("salvar_cartao") == "on"

                    if salvar_cartao:
                        cursor.execute("""
                            INSERT INTO CARTAO_CRED (
                                id_usuario,
                                titular_cartao,
                                final_cartao,
                                validade_cartao
                            )
                            VALUES (%s, %s, %s, %s)
                        """, (
                            id_usuario,
                            nome_cartao,
                            numero_cartao[-4:],
                            validade
                        ))

            # Localiza o carrinho aberto.
            id_carrinho = obter_carrinho_aberto(
                cursor,
                id_usuario,
                criar=False
            )

            if id_carrinho is None:
                flash("Seu carrinho está vazio.", "erro")
                return redirect(url_for("carrinho"))

            cursor.execute(
                "SELECT COUNT(*) AS total FROM ITEM_CARRINHO WHERE id_carrinho = %s",
                (id_carrinho,)
            )
            if cursor.fetchone()["total"] == 0:
                flash("Adicione pelo menos um produto antes de finalizar.", "erro")
                return redirect(url_for("carrinho"))

            # Mantém o comportamento de finalização que já existia no projeto.
            # Registra a forma de pagamento e a finalização do pedido.
            cursor.execute("""
                INSERT INTO FORMA_PAG (id_usuario, tipo_pagamento)
                VALUES (%s, %s)
            """, (id_usuario, pagamento))
            id_pag = cursor.lastrowid

            cursor.execute("""
                INSERT INTO FINAL_PAG
                    (id_pag, id_carrinho, id_endereco, id_usuario, frete, forma_de_envio, parcelas)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (
                id_pag,
                id_carrinho,
                endereco["id_endereco"],
                id_usuario,
                0.00,
                "A combinar",
                1
            ))

            cursor.execute("""
                UPDATE CARRINHO
                SET s_carrinho = 'finalizado'
                WHERE id_carrinho = %s
            """, (id_carrinho,))

            conexao.commit()

            flash("Pedido finalizado com sucesso!", "sucesso")
            return redirect(url_for("catalogo"))

        # GET: carrega os produtos do carrinho.
        id_carrinho = obter_carrinho_aberto(
            cursor,
            id_usuario,
            criar=False
        )

        items = []
        total = 0.0
        cartoes = []

        if id_carrinho:
            cursor.execute("""
                SELECT
                    i.id_carrinho,
                    i.id_produto,
                    i.quantidade,
                    i.preco_unitario,
                    i.quantidade * i.preco_unitario AS subtotal,
                    p.descricao_prod,
                    p.marca_produto,
                    p.categoria,
                    p.imagem
                FROM ITEM_CARRINHO i
                INNER JOIN PRODUTO p
                    ON p.id_produto = i.id_produto
                WHERE i.id_carrinho = %s
                ORDER BY i.id_produto
            """, (id_carrinho,))

            items = cursor.fetchall()

            items = [
                {
                    **item,
                    "imagem": normalizar_imagem_produto(
                        item.get("imagem")
                    )
                }
                for item in items
            ]

            total = sum(
                float(item["subtotal"])
                for item in items
            )

        # Busca apenas os cartões do usuário logado.
        cursor.execute("""
            SELECT
                id_cartao,
                titular_cartao AS nome_titular,
                CONCAT('**** **** **** ', final_cartao) AS numero_cartao,
                validade_cartao AS validade
            FROM CARTAO_CRED
            WHERE id_usuario = %s
            ORDER BY id_cartao DESC
        """, (id_usuario,))

        cartoes = cursor.fetchall()

        conexao.commit()

    except Error as erro:
        if conexao:
            conexao.rollback()

        return f"Erro ao carregar ou finalizar compra: {erro}"

    finally:
        fechar_banco(conexao, cursor)

    return render_template(
        "finalizar_compra.html",
        items=items,
        total=total,
        cartoes=cartoes,
        endereco=endereco
    )


# =========================================================

# AUMENTAR QUANTIDADE

# =========================================================



@app.route("/aumentar_quantidade/<int:product_id>", methods=["POST"])

def aumentar_quantidade(product_id):



    if "usuario_id" not in session:

        return redirect(url_for("login"))



    id_usuario = int(session["usuario_id"])



    conexao = None

    cursor = None



    try:



        conexao = conectar_banco()

        cursor = conexao.cursor(dictionary=True)



        id_carrinho = obter_carrinho_aberto(

            cursor,

            id_usuario,

            criar=False

        )



        if id_carrinho is None:

            return "Carrinho não encontrado."



        cursor.execute(

            """

            SELECT

                i.quantidade,

                p.preco_prod,

                p.estoque



            FROM ITEM_CARRINHO i



            INNER JOIN PRODUTO p

                ON p.id_produto = i.id_produto



            WHERE i.id_carrinho = %s

            AND i.id_produto = %s

            """,

            (id_carrinho, product_id)

        )



        item = cursor.fetchone()



        if item is None:

            return "Item não encontrado."



        if item["quantidade"] >= item["estoque"]:

            return redirect(url_for("carrinho", erro="Quantidade máxima disponível em estoque."))



        cursor.execute(

            """

            UPDATE ITEM_CARRINHO

            SET

                quantidade = quantidade + 1,

                preco_unitario = %s

            WHERE id_carrinho = %s

            AND id_produto = %s

            """,

            (item["preco_prod"], id_carrinho, product_id)

        )



        ajustar_estoque_produto(cursor, product_id, -1)

        atualizar_totais_carrinho(cursor, id_carrinho)



        conexao.commit()



    except Error:



        if conexao:

            conexao.rollback()



        return "Não foi possível atualizar o carrinho. Tente novamente."



    finally:



        fechar_banco(conexao, cursor)



    return redirect(url_for("carrinho"))





# =========================================================

# DIMINUIR QUANTIDADE

# =========================================================



@app.route("/diminuir_quantidade/<int:product_id>", methods=["POST"])

def diminuir_quantidade(product_id):



    if "usuario_id" not in session:

        return redirect(url_for("login"))



    id_usuario = int(session["usuario_id"])



    conexao = None

    cursor = None



    try:



        conexao = conectar_banco()

        cursor = conexao.cursor(dictionary=True)



        id_carrinho = obter_carrinho_aberto(

            cursor,

            id_usuario,

            criar=False

        )



        if id_carrinho is not None:



            cursor.execute(

                """

                SELECT quantidade

                FROM ITEM_CARRINHO

                WHERE id_carrinho = %s

                AND id_produto = %s

                """,

                (id_carrinho, product_id)

            )



            item = cursor.fetchone()



            if item:



                if item["quantidade"] > 1:



                    cursor.execute(

                        """

                        UPDATE ITEM_CARRINHO

                        SET quantidade = quantidade - 1

                        WHERE id_carrinho = %s

                        AND id_produto = %s

                        """,

                        (id_carrinho, product_id)

                    )

                    ajustar_estoque_produto(cursor, product_id, 1)



                else:



                    cursor.execute(

                        """

                        DELETE FROM ITEM_CARRINHO

                        WHERE id_carrinho = %s

                        AND id_produto = %s

                        """,

                        (id_carrinho, product_id)

                    )

                    ajustar_estoque_produto(cursor, product_id, 1)



                atualizar_totais_carrinho(cursor, id_carrinho)



        conexao.commit()



    except Error:



        if conexao:

            conexao.rollback()



        return "Não foi possível atualizar o carrinho. Tente novamente."



    finally:



        fechar_banco(conexao, cursor)



    return redirect(url_for("carrinho"))





# =========================================================

# REMOVER DO CARRINHO

# =========================================================



@app.route("/remove_from_cart/<int:product_id>", methods=["POST"])

def remove_from_cart(product_id):



    if "usuario_id" not in session:

        return redirect(url_for("login"))



    id_usuario = int(session["usuario_id"])



    conexao = None

    cursor = None



    try:



        conexao = conectar_banco()

        cursor = conexao.cursor(dictionary=True)



        id_carrinho = obter_carrinho_aberto(

            cursor,

            id_usuario,

            criar=False

        )



        if id_carrinho is not None:



            cursor.execute(

                """

                SELECT quantidade

                FROM ITEM_CARRINHO

                WHERE id_carrinho = %s

                AND id_produto = %s

                """,

                (id_carrinho, product_id)

            )

            item = cursor.fetchone()



            if item is not None:

                ajustar_estoque_produto(cursor, product_id, item["quantidade"])



            cursor.execute(

                """

                DELETE FROM ITEM_CARRINHO

                WHERE id_carrinho = %s

                AND id_produto = %s

                """,

                (id_carrinho, product_id)

            )



            atualizar_totais_carrinho(cursor, id_carrinho)



        conexao.commit()



    except Error:



        if conexao:

            conexao.rollback()



        return "Não foi possível remover o carrinho. Tente novamente."



    finally:



        fechar_banco(conexao, cursor)



    return redirect(url_for("carrinho"))





# =========================================================

# DETALHES DO PRODUTO

# =========================================================



@app.route("/produto/<int:product_id>")

def detalhes_produto(product_id):

    conexao = None

    cursor = None



    try:

        conexao = conectar_banco()

        cursor = conexao.cursor(dictionary=True)



        cursor.execute(

            """

            SELECT

                id_produto,

                descricao_prod,

                preco_prod,

                marca_produto,

                modelo_scania,

                categoria,

                imagem,

                estoque

            FROM PRODUTO

            WHERE id_produto = %s

            """,

            (product_id,)

        )



        produto = cursor.fetchone()



        if produto is None:

            return redirect(url_for("catalogo"))



        produto["imagem"] = normalizar_imagem_produto(

            produto.get("imagem")

        )



    except Error:

        app.logger.exception("Erro ao carregar detalhes do produto")

        return "Não foi possível carregar os detalhes do produto.", 500



    finally:

        fechar_banco(conexao, cursor)



    return render_template("produto.html", produto=produto)





# =========================================================

# EXECUTAR

# =========================================================



if __name__ == "__main__":



    app.run(debug=True)