
from flask import Flask, redirect, url_for, render_template, request, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_required, current_user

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


# Modelo do cronograma
class Cronograma(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)
    data = db.Column(db.String(10), nullable=False)
    lembrete = db.Column(db.String(200))

    atividades = db.relationship(
        "Atividade",
        backref="cronograma",
        cascade="all, delete-orphan"
    )


# Modelo das atividades
class Atividade(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    cronograma_id = db.Column(db.Integer, db.ForeignKey("cronograma.id"), nullable=False)
    nome = db.Column(db.String(150), nullable=False)
    horario_inicio = db.Column(db.String(10))
    horario_fim = db.Column(db.String(10))


# Buscar usuário pelo ID
@login_manager.user_loader
def carregar_usuario(usuario_id):
    return db.session.get(Usuario, int(usuario_id))


# Registrar o Blueprint de autenticação
from auth import criar_blueprint_auth

auth = criar_blueprint_auth(Usuario)
app.register_blueprint(auth)


# Página inicial - primeiro acesso ao Estuda+
@app.route("/")
def inicio():
    return render_template("inicial.html")


# Tela principal 
@app.route("/tela_principal")
@login_required
def tela_principal():
    return render_template("tela_principal.html")


# Página do cronograma
@app.route("/cronograma")
@login_required
def cronograma():
    cronogramas = Cronograma.query.filter_by(
        usuario_id=current_user.id
    ).order_by(Cronograma.data.desc()).all()

    return render_template(
        "cronograma.html",
        cronogramas=cronogramas
    )


# Página para criar cronograma
@app.route("/cronograma/criar", methods=["GET", "POST"])
@login_required
def criar_cronograma():

    if request.method == "POST":

        data = request.form.get("data")
        materias = request.form.getlist("materia[]")
        nomes = request.form.getlist("atividade_nome[]")
        inicios = request.form.getlist("horario_inicio[]")
        finais = request.form.getlist("horario_fim[]")

        ativar_lembrete = request.form.get("ativar_lembrete")
        lembrete = request.form.get("lembrete") if ativar_lembrete else None

        if not data:
            flash("Selecione uma data.")
            return redirect(url_for("criar_cronograma"))

        novo = Cronograma(
            usuario_id=current_user.id,
            data=data,
            lembrete=lembrete
        )

        for i in range(len(nomes)):

            if not nomes[i].strip() or not materias[i].strip():
                continue

            atividade = Atividade(
                nome=materias[i] + " - " + nomes[i],
                horario_inicio=inicios[i] if i < len(inicios) else None,
                horario_fim=finais[i] if i < len(finais) else None
            )

            novo.atividades.append(atividade)

        if not novo.atividades:
            flash("Adicione pelo menos uma atividade.")
            return redirect(url_for("criar_cronograma"))

        db.session.add(novo)
        db.session.commit()

        flash("Cronograma criado com sucesso!")
        return redirect(url_for("cronograma"))

    return render_template("criar_cronograma.html")


# Excluir cronograma
@app.route("/cronograma/excluir/<int:id>", methods=["POST"])
@login_required
def excluir_cronograma(id):

    item = Cronograma.query.filter_by(
        id=id,
        usuario_id=current_user.id
    ).first_or_404()

    db.session.delete(item)
    db.session.commit()

    flash("Cronograma excluído com sucesso!")
    return redirect(url_for("cronograma"))

@app.route("/materias")
@login_required
def materias():
    return render_template("materias.html")

@app.route("/simulados")
@login_required
def simulados():
    return render_template("simulados.html")

@app.route("/desempenho")
@login_required
def desempenho():
    return render_template("desempenho.html")

# Criar tabelas
with app.app_context():
    db.create_all()


# Executar o projeto
if __name__ == "__main__":
    app.run(debug=True)
