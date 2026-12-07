"""Cestas da Comunidade: cadastro de famílias para receber cestas básicas."""
import csv
import io
import os
import re
import sqlite3
from datetime import date
from functools import wraps

from flask import (Flask, Response, flash, g, redirect, render_template,
                   request, session, url_for)

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "troque-esta-chave")
DATABASE = os.environ.get("DATABASE", "cestas.db")
APP_PASSWORD = os.environ.get("APP_PASSWORD", "cestas123")

SCHEMA = """
CREATE TABLE IF NOT EXISTS familias (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    responsavel TEXT NOT NULL,
    documento TEXT,
    telefone TEXT,
    endereco TEXT,
    bairro TEXT,
    moradores INTEGER NOT NULL DEFAULT 1,
    criancas INTEGER NOT NULL DEFAULT 0,
    observacoes TEXT,
    ativa INTEGER NOT NULL DEFAULT 1,
    criada_em TEXT NOT NULL DEFAULT (date('now'))
);
CREATE TABLE IF NOT EXISTS entregas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    familia_id INTEGER NOT NULL REFERENCES familias(id) ON DELETE CASCADE,
    data TEXT NOT NULL,
    observacao TEXT
);
"""


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
        g.db.executescript(SCHEMA)
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("logado"):
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


def ler_formulario():
    f = request.form
    def inteiro(nome, minimo):
        try:
            return max(minimo, int(f.get(nome, minimo)))
        except ValueError:
            return minimo
    return {
        "responsavel": f.get("responsavel", "").strip(),
        "documento": f.get("documento", "").strip(),
        "telefone": f.get("telefone", "").strip(),
        "endereco": f.get("endereco", "").strip(),
        "bairro": f.get("bairro", "").strip(),
        "moradores": inteiro("moradores", 1),
        "criancas": inteiro("criancas", 0),
        "observacoes": f.get("observacoes", "").strip(),
    }


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form.get("senha") == APP_PASSWORD:
            session["logado"] = True
            return redirect(url_for("index"))
        flash("Senha incorreta. Tente novamente.", "erro")
    return render_template("login.html")


@app.route("/sair")
def sair():
    session.clear()
    return redirect(url_for("login"))


@app.route("/")
@login_required
def index():
    busca = request.args.get("q", "").strip()
    mostrar = request.args.get("mostrar", "ativas")
    sql = """
        SELECT f.*, (SELECT MAX(data) FROM entregas e WHERE e.familia_id = f.id)
               AS ultima_entrega
        FROM familias f WHERE 1=1
    """
    params = []
    if busca:
        sql += " AND (f.responsavel LIKE ? OR f.bairro LIKE ? OR f.telefone LIKE ?)"
        params += [f"%{busca}%"] * 3
    if mostrar == "ativas":
        sql += " AND f.ativa = 1"
    elif mostrar == "inativas":
        sql += " AND f.ativa = 0"
    sql += " ORDER BY f.responsavel COLLATE NOCASE"
    familias = get_db().execute(sql, params).fetchall()
    total = get_db().execute(
        "SELECT COUNT(*) FROM familias WHERE ativa = 1").fetchone()[0]
    return render_template("index.html", familias=familias, busca=busca,
                           mostrar=mostrar, total=total)


@app.route("/familias/nova", methods=["GET", "POST"])
@login_required
def nova():
    if request.method == "POST":
        dados = ler_formulario()
        if not dados["responsavel"]:
            flash("Informe o nome do responsável.", "erro")
            return render_template("form.html", familia=dados, titulo="Nova família")
        db = get_db()
        cur = db.execute(
            """INSERT INTO familias (responsavel, documento, telefone, endereco,
               bairro, moradores, criancas, observacoes)
               VALUES (:responsavel, :documento, :telefone, :endereco,
               :bairro, :moradores, :criancas, :observacoes)""", dados)
        db.commit()
        flash("Família cadastrada.", "ok")
        return redirect(url_for("detalhe", familia_id=cur.lastrowid))
    return render_template("form.html", familia={"moradores": 1, "criancas": 0},
                           titulo="Nova família")


@app.route("/familias/<int:familia_id>")
@login_required
def detalhe(familia_id):
    db = get_db()
    familia = db.execute("SELECT * FROM familias WHERE id = ?",
                         (familia_id,)).fetchone()
    if familia is None:
        return redirect(url_for("index"))
    entregas = db.execute(
        "SELECT * FROM entregas WHERE familia_id = ? ORDER BY data DESC",
        (familia_id,)).fetchall()
    return render_template("detalhe.html", familia=familia, entregas=entregas,
                           hoje=date.today().isoformat())


@app.route("/familias/<int:familia_id>/editar", methods=["GET", "POST"])
@login_required
def editar(familia_id):
    db = get_db()
    familia = db.execute("SELECT * FROM familias WHERE id = ?",
                         (familia_id,)).fetchone()
    if familia is None:
        return redirect(url_for("index"))
    if request.method == "POST":
        dados = ler_formulario()
        if not dados["responsavel"]:
            flash("Informe o nome do responsável.", "erro")
            return render_template("form.html", familia=dados, titulo="Editar família")
        dados["id"] = familia_id
        db.execute(
            """UPDATE familias SET responsavel=:responsavel, documento=:documento,
               telefone=:telefone, endereco=:endereco, bairro=:bairro,
               moradores=:moradores, criancas=:criancas, observacoes=:observacoes
               WHERE id=:id""", dados)
        db.commit()
        flash("Cadastro atualizado.", "ok")
        return redirect(url_for("detalhe", familia_id=familia_id))
    return render_template("form.html", familia=familia, titulo="Editar família")


@app.post("/familias/<int:familia_id>/ativar")
@login_required
def alternar_ativa(familia_id):
    db = get_db()
    db.execute("UPDATE familias SET ativa = 1 - ativa WHERE id = ?", (familia_id,))
    db.commit()
    return redirect(url_for("detalhe", familia_id=familia_id))


@app.post("/familias/<int:familia_id>/excluir")
@login_required
def excluir(familia_id):
    db = get_db()
    db.execute("DELETE FROM familias WHERE id = ?", (familia_id,))
    db.commit()
    flash("Família excluída.", "ok")
    return redirect(url_for("index"))


@app.post("/familias/<int:familia_id>/entregas")
@login_required
def registrar_entrega(familia_id):
    data = request.form.get("data") or date.today().isoformat()
    db = get_db()
    db.execute("INSERT INTO entregas (familia_id, data, observacao) VALUES (?, ?, ?)",
               (familia_id, data, request.form.get("observacao", "").strip()))
    db.commit()
    flash("Entrega registrada.", "ok")
    return redirect(url_for("detalhe", familia_id=familia_id))


@app.post("/entregas/<int:entrega_id>/excluir")
@login_required
def excluir_entrega(entrega_id):
    db = get_db()
    row = db.execute("SELECT familia_id FROM entregas WHERE id = ?",
                     (entrega_id,)).fetchone()
    if row is None:
        return redirect(url_for("index"))
    db.execute("DELETE FROM entregas WHERE id = ?", (entrega_id,))
    db.commit()
    return redirect(url_for("detalhe", familia_id=row["familia_id"]))


@app.route("/relatorio")
@login_required
def relatorio():
    mes = request.args.get("mes", "").strip()
    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", mes):
        mes = date.today().strftime("%Y-%m")
    linhas = get_db().execute(
        """SELECT COALESCE(NULLIF(TRIM(f.bairro), ''), 'Sem bairro') AS bairro,
                  COUNT(e.id) AS cestas,
                  COUNT(DISTINCT f.id) AS familias
           FROM entregas e JOIN familias f ON f.id = e.familia_id
           WHERE substr(e.data, 1, 7) = ?
           GROUP BY bairro ORDER BY cestas DESC, bairro COLLATE NOCASE""",
        (mes,)).fetchall()
    total = sum(l["cestas"] for l in linhas)
    return render_template("relatorio.html", linhas=linhas, mes=mes, total=total)


@app.route("/exportar.csv")
@login_required
def exportar():
    linhas = get_db().execute(
        "SELECT id, responsavel, documento, telefone, endereco, bairro, "
        "moradores, criancas, observacoes, ativa, criada_em "
        "FROM familias ORDER BY responsavel COLLATE NOCASE").fetchall()
    saida = io.StringIO()
    escritor = csv.writer(saida)
    escritor.writerow(linhas[0].keys() if linhas else
                      ["id", "responsavel", "documento", "telefone", "endereco",
                       "bairro", "moradores", "criancas", "observacoes", "ativa",
                       "criada_em"])
    for linha in linhas:
        escritor.writerow(list(linha))
    return Response("\ufeff" + saida.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition":
                             "attachment; filename=familias.csv"})


if __name__ == "__main__":
    app.run(debug=True)
