
from flask import Flask, redirect, url_for, render_template, request, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_required, current_user
from datetime import datetime
from sqlalchemy import or_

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


# Modelo das metas
class Meta(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(100), nullable=False)
    descricao = db.Column(db.Text)
    data_conclusao = db.Column(db.Date, nullable=False)
    progresso = db.Column(db.Integer, default=0)

    usuario_id = db.Column(
        db.Integer,
        db.ForeignKey("usuario.id"),
        nullable=False
    )


# Buscar usuário pelo ID
@login_manager.user_loader
def carregar_usuario(usuario_id):
    return db.session.get(Usuario, int(usuario_id))


# Registrar o Blueprint de autenticação
from auth import criar_blueprint_auth

auth = criar_blueprint_auth(Usuario, db)
app.register_blueprint(auth)


# Página inicial
@app.route("/")
def inicio():
    return render_template("inicial.html")


# Tela principal
@app.route("/tela_principal")
@login_required
def tela_principal():
    return render_template("tela_principal.html")

# Tela de pesquisa
@app.route("/buscar")
@login_required
def buscar():

    termo = request.args.get("q", "").strip()

    cronogramas = []
    atividades = []
    metas_encontradas = []

    if termo:
        like = f"%{termo}%"

        cronogramas = Cronograma.query.filter(
            Cronograma.usuario_id == current_user.id,
            or_(
                Cronograma.data.ilike(like),
                Cronograma.lembrete.ilike(like)
            )
        ).all()

        atividades = Atividade.query.join(Cronograma).filter(
            Cronograma.usuario_id == current_user.id,
            Atividade.nome.ilike(like)
        ).all()

        metas_encontradas = Meta.query.filter(
            Meta.usuario_id == current_user.id,
            or_(
                Meta.titulo.ilike(like),
                Meta.descricao.ilike(like)
            )
        ).all()

    return render_template(
        "buscar.html",
        termo=termo,
        cronogramas=cronogramas,
        atividades=atividades,
        metas=metas_encontradas
    )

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


# Editar cronograma
@app.route("/cronograma/editar/<int:id>", methods=["GET", "POST"])
@login_required
def editar_cronograma(id):

    item = Cronograma.query.filter_by(
        id=id,
        usuario_id=current_user.id
    ).first_or_404()

    if request.method == "POST":

        data = request.form.get("data")
        nomes = request.form.getlist("atividade_nome[]")
        materias = request.form.getlist("materia[]")
        inicios = request.form.getlist("horario_inicio[]")
        finais = request.form.getlist("horario_fim[]")

        if not data:
            flash("Selecione uma data.")
            return redirect(url_for("editar_cronograma", id=id))

        novas_atividades = []

        for i in range(len(nomes)):
            if i < len(materias) and nomes[i].strip() and materias[i].strip():
                atividade = Atividade(
                    nome=materias[i] + " - " + nomes[i],
                    horario_inicio=inicios[i] if i < len(inicios) else None,
                    horario_fim=finais[i] if i < len(finais) else None
                )
                novas_atividades.append(atividade)

        if not novas_atividades:
            flash("Adicione pelo menos uma atividade.")
            return redirect(url_for("editar_cronograma", id=id))

        item.data = data
        item.lembrete = request.form.get("lembrete") or None

        item.atividades.clear()
        item.atividades.extend(novas_atividades)

        db.session.commit()

        flash("Cronograma atualizado com sucesso!")
        return redirect(url_for("cronograma"))

    return render_template(
        "editar_cronograma.html",
        item=item
    )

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


# Matérias
@app.route("/materias")
@login_required
def materias():
    return render_template("materias.html")


# Simulados
@app.route("/simulados")
@login_required
def simulados():
    return render_template("simulados.html")


# Realizar simulado
@app.route("/simulados/<materia>")
@login_required
def realizar_simulado(materia):

    if materia not in ["matematica", "fisica", "portugues", "ingles"]:
        return redirect(url_for("simulados"))

    return render_template(
        "realizar_simulado.html",
        materia=materia
    )


# Desempenho
@app.route("/desempenho")
@login_required
def desempenho():
    return render_template("desempenho.html")


# Página de configurações
@app.route("/configuracoes")
@login_required
def configuracoes():
    return render_template("configuracoes.html")

# Página de perfil
@app.route('/perfil')
@login_required
def perfil():
    return render_template('perfil.html', usuario=current_user)

# Página de dicas de estudos
@app.route("/dicas")
@login_required
def dicas():
    return render_template("dicas.html")

@app.route('/ajuda')
@login_required
def ajuda():
    return render_template('ajuda.html')

# Página das metas
@app.route("/metas")
@login_required
def metas():

    filtro = request.args.get("filtro", "andamento")

    consulta = Meta.query.filter_by(
        usuario_id=current_user.id
    )

    if filtro == "andamento":
        lista_metas = consulta.filter(
            Meta.progresso < 100
        ).all()

    elif filtro == "concluidas":
        lista_metas = consulta.filter(
            Meta.progresso == 100
        ).all()

    else:
        lista_metas = consulta.all()

    return render_template(
        "metas.html",
        metas=lista_metas,
        filtro=filtro
    )


@app.route("/metas/concluir/<int:id>", methods=["POST"])
@login_required
def concluir_meta(id):

    meta = Meta.query.filter_by(
        id=id,
        usuario_id=current_user.id
    ).first_or_404()

    if meta.progresso == 100:
        meta.progresso = 0
    else:
        meta.progresso = 100

    db.session.commit()

    return redirect(url_for(
        "metas",
        filtro=request.form.get("filtro", "andamento")
    ))


# Página para criar uma nova meta
@app.route("/metas/nova", methods=["GET", "POST"])
@login_required
def nova_meta():

    if request.method == "POST":

        titulo = request.form.get("titulo")
        descricao = request.form.get("descricao")
        data_conclusao = request.form.get("data_conclusao")

        if not titulo or not data_conclusao:
            flash("Preencha o título e a data da meta.")
            return redirect(url_for("nova_meta"))

        nova = Meta(
            titulo=titulo,
            descricao=descricao,
            data_conclusao=datetime.strptime(
                data_conclusao, "%Y-%m-%d"
            ).date(),
            progresso=0,
            usuario_id=current_user.id
        )

        db.session.add(nova)
        db.session.commit()

        return redirect(url_for("metas"))

    return render_template("nova_meta.html")


# Criar tabelas
with app.app_context():
    db.create_all()


# Executar o projeto
if __name__ == "__main__":
    app.run(debug=True)
