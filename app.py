
from flask import Flask, redirect, url_for, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin

app = Flask(__name__)

# Configurações
app.config["SECRET_KEY"] = "estuda-chave-secreta"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///estuda.db"

# Banco de dados
db = SQLAlchemy(app)

# Configuração do Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "auth.login"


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


# Registrar o Blueprint de autenticação
from auth import criar_blueprint_auth

auth = criar_blueprint_auth(Usuario)
app.register_blueprint(auth)


# Página inicial
@app.route("/")
def inicio():
    return render_template("inicial.html")


# Criar tabelas
with app.app_context():
    db.create_all()


# Executar o projeto
if __name__ == "__main__":
    app.run(debug=True)
