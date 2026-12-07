"""Acesso ao banco SQLite: uma conexão por requisição, fechada ao final dela."""
import sqlite3

from flask import current_app, g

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
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
        g.db.executescript(SCHEMA)
    return g.db


def close_db(_exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()
