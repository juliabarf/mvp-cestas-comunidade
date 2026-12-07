"""Proteções de segurança: CSRF, configuração de sessão e avisos de configuração."""
import hmac
import secrets

from flask import abort, request, session

SENHA_PADRAO = "cestas123"
CHAVE_PADRAO = "troque-esta-chave"


def token_csrf():
    if "csrf" not in session:
        session["csrf"] = secrets.token_hex(16)
    return session["csrf"]


def comparar(a, b):
    """Comparação em tempo constante, para não vazar a senha por tempo de resposta."""
    return hmac.compare_digest(a.encode("utf-8"), b.encode("utf-8"))


def init_app(app, senha, chave):
    app.config.setdefault("CSRF_ATIVO", True)
    app.config.update(
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )
    app.jinja_env.globals["csrf_token"] = token_csrf

    @app.before_request
    def verificar_csrf():
        if not app.config["CSRF_ATIVO"] or request.method not in ("POST", "PUT", "PATCH", "DELETE"):
            return
        esperado = session.get("csrf", "")
        # token vazio na sessão nunca vale: "" == "" não pode passar na validação
        if not esperado or not comparar(request.form.get("csrf_token", ""), esperado):
            abort(400, "Sessão expirada. Volte à página anterior e tente de novo.")

    if senha == SENHA_PADRAO:
        app.logger.warning("APP_PASSWORD não definida: usando a senha padrão. Troque antes de usar dados reais.")
    if chave == CHAVE_PADRAO:
        app.logger.warning("SECRET_KEY não definida: usando a chave padrão. Defina uma chave aleatória.")
