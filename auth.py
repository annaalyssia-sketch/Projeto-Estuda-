
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user
from werkzeug.security import check_password_hash



def criar_blueprint_auth(Usuario):
    auth = Blueprint("auth", __name__)

    # Página de login
    @auth.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            email = request.form["email"]
            senha = request.form["senha"]

            usuario = Usuario.query.filter_by(email=email).first()

            if usuario and check_password_hash(usuario.senha, senha):
                login_user(usuario)
                flash("Login realizado com sucesso!")
                return redirect(url_for("inicio"))

            flash("E-mail ou senha incorretos!")

        return render_template("login.html")

    # Página de cadastro
    @auth.route("/cadastro", methods=["GET", "POST"])
    def cadastro():
        return render_template("cadastro.html")

    # Página de esqueci a senha
    @auth.route("/esqueceu-senha")
    def esqueceu_senha():
        return render_template("esqueceu_senha.html")

    # Página de logout
    @auth.route("/logout", methods=["GET", "POST"])
    def logout():
        if request.method == "POST":
            logout_user()
            return redirect(url_for("auth.login"))

        return render_template("logout.html")

    # Página de senha alterada
    @auth.route("/senha_alterada")
    def senha_alterada():
        return render_template("senha_alterada.html")

    # Redefinir senha
    @auth.route("/redefinir_senha", methods=["GET", "POST"])
    def redefinir_senha():
        if request.method == "POST":
            senha = request.form.get("senha")
            confirmar_senha = request.form.get("confirmar_senha")

            if not senha or senha != confirmar_senha:
                flash("As senhas não são iguais.", "erro")
                return redirect(url_for("auth.redefinir_senha"))

            if len(senha) < 8:
                flash("A senha precisa ter pelo menos 8 caracteres.", "erro")
                return redirect(url_for("auth.redefinir_senha"))

            return redirect(url_for("auth.senha_alterada"))

        return render_template("redefinir_senha.html")

    return auth
