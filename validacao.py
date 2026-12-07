"""Leitura e validação dos dados vindos dos formulários."""
from datetime import date

LIMITES = {
    "responsavel": 120,
    "documento": 30,
    "telefone": 30,
    "endereco": 200,
    "bairro": 80,
    "observacoes": 500,
}
MAX_PESSOAS = 99


def _texto(form, nome):
    return form.get(nome, "").strip()[: LIMITES[nome]]


def _inteiro(form, nome, minimo):
    try:
        valor = int(form.get(nome, minimo))
    except ValueError:
        return minimo
    return min(MAX_PESSOAS, max(minimo, valor))


def ler_familia(form):
    return {
        "responsavel": _texto(form, "responsavel"),
        "documento": _texto(form, "documento"),
        "telefone": _texto(form, "telefone"),
        "endereco": _texto(form, "endereco"),
        "bairro": _texto(form, "bairro"),
        "moradores": _inteiro(form, "moradores", 1),
        "criancas": _inteiro(form, "criancas", 0),
        "observacoes": _texto(form, "observacoes"),
    }


def ler_observacao(form):
    return form.get("observacao", "").strip()[:200]


def data_iso(valor):
    """Devolve a data no formato AAAA-MM-DD ou None se for inválida.

    Sem isso, qualquer texto seria gravado como data e quebraria o filtro
    por mês do relatório.
    """
    if not valor:
        return date.today().isoformat()
    try:
        return date.fromisoformat(valor).isoformat()
    except ValueError:
        return None
