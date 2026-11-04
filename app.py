
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user
from werkzeug.security import check_password_hash


app = Flask(__name__)

app.config["SECRET_KEY"] = "estuda-chave-secreta"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///estuda.db"

db = SQLAlchemy(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"


# Modelo de usuário
class Usuario(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    senha = db.Column(db.String(255), nullable=False)


# Buscar usuário pelo ID
@login_manager.user_loader
def carregar_usuario(usuario_id):
    return db.session.get(Usuario, int(usuario_id))

# Página inicial
@app.route("/")
def inicio():
    return redirect(url_for("login"))


# Página de login
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        senha = request.form["senha"]

        usuario = Usuario.query.filter_by(email=email).first()

        if usuario and check_password_hash(usuario.senha, senha):

            login_user(usuario)

            flash("Login realizado com sucesso!")

            return redirect(url_for("inicio"))

        else:
            flash("E-mail ou senha incorretos!")

    return render_template("login.html")

# Página de esqueceu senha 
@app.route("/esqueceu-senha")
def esqueceu_senha():
    return render_template("esqueceu_senha.html")

# Página de logout
@app.route("/logout", methods=["GET", "POST"])
def logout():
    if request.method == "POST":
        logout_user()
        return redirect(url_for("login"))
    return render_template("logout.html")

# Página de senha alterada
@app.route("/senha_alterada")
def senha_alterada():
    return render_template("senha_alterada.html")

# Redefinir senha 
@app.route("/redefinir_senha", methods = ["GET", "POST"])
def redefinir_senha():
    if request.method == "POST":
        senha = request.form.get("senha")
        confirmar_senha = request.form.get("confirmar_senha")

        if senha != confirmar_senha:
            flash("As senhas não são iguais.", "erro")
            return redirect(url_for("redefinir_senha"))

        if len(senha) < 8:
            flash("A senha precisa ter pelo menos 8 caracteres.", "erro")
            return redirect(url_for("redefinir_senha"))
        return redirect(url_for("senha_alterada"))
    return render_template("redefinir_senha.html")

# Página de cadastro
@app.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    return render_template("cadastro.html")



# Criar tabelas
with app.app_context():
    db.create_all()


# Executar o projeto
if __name__ == "__main__":
    app.run(debug=True)
