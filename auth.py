
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user
from werkzeug.security import check_password_hash, generate_password_hash


def criar_blueprint_auth(Usuario, db):
    auth = Blueprint("auth", __name__)

    # Página de login
    @auth.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            email = request.form.get("email")
            senha = request.form.get("senha")

            usuario = Usuario.query.filter_by(email=email).first()

            if usuario and check_password_hash(usuario.senha, senha):
                login_user(usuario)
                flash("Login realizado com sucesso!")
                return redirect(url_for("tela_principal"))

            flash("E-mail ou senha incorretos!")

        return render_template("login.html")

    # Página de cadastro
    @auth.route("/cadastro", methods=["GET", "POST"])
    def cadastro():
        if request.method == "POST":
            nome = request.form.get("nome")
            email = request.form.get("email")
            senha = request.form.get("senha")
            confirmar_senha = request.form.get("confirmar_senha")

            if not nome or not email or not senha or not confirmar_senha:
                flash("Preencha todos os campos.")
                return redirect(url_for("auth.cadastro"))

            if senha != confirmar_senha:
                flash("As senhas não são iguais.")
                return redirect(url_for("auth.cadastro"))

            if len(senha) < 8:
                flash("A senha precisa ter pelo menos 8 caracteres.")
                return redirect(url_for("auth.cadastro"))

            usuario_existente = Usuario.query.filter_by(email=email).first()

            if usuario_existente:
                flash("Este e-mail já está cadastrado.")
                return redirect(url_for("auth.cadastro"))

            novo_usuario = Usuario(
                nome=nome,
                email=email,
                senha=generate_password_hash(senha)
            )

            db.session.add(novo_usuario)
            db.session.commit()

            return redirect(url_for("auth.cadastro_sucesso"))

        return render_template("cadastro.html")

    # Cadastro realizado com sucesso
    @auth.route("/cadastro-sucesso")
    def cadastro_sucesso():
        return render_template("cadastro_sucesso.html")

    # Página de logout
    @auth.route("/logout", methods=["GET", "POST"])
    def logout():
        if request.method == "POST":
            logout_user()
            return redirect(url_for("inicio"))

        return render_template("logout.html")

   
    # Solicitar recuperação de senha
    @auth.route("/esqueceu-senha", methods=["GET", "POST"])
    def esqueceu_senha():
        if request.method == "POST":
            email = request.form.get("email")
            usuario = Usuario.query.filter_by(email=email).first()

            if usuario:
                return redirect(url_for("auth.redefinir_senha", email=email))

            flash("E-mail não encontrado.")

        return render_template("esqueceu_senha.html")

    # Página de senha alterada
    @auth.route("/senha_alterada")
    def senha_alterada():
        return render_template("senha_alterada.html")

    # Redefinir senha
    @auth.route("/redefinir_senha", methods=["GET", "POST"])
    def redefinir_senha():
        email = request.args.get("email") or request.form.get("email")
        usuario = Usuario.query.filter_by(email=email).first()

        if not usuario:
            flash("Usuário não encontrado.")
            return redirect(url_for("auth.esqueceu_senha"))

        if request.method == "POST":
            senha = request.form.get("senha")
            confirmar_senha = request.form.get("confirmar_senha")

            if not senha or senha != confirmar_senha:
                flash("As senhas não são iguais.")
                return redirect(url_for("auth.redefinir_senha", email=email))

            if len(senha) < 8:
                flash("A senha precisa ter pelo menos 8 caracteres.")
                return redirect(url_for("auth.redefinir_senha", email=email))

            usuario.senha = generate_password_hash(senha)
            db.session.commit()

            return redirect(url_for("auth.senha_alterada"))

        return render_template("redefinir_senha.html", email=email)
    return auth
    
