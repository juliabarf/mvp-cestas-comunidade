"""Leitura dos dados do formulário de família."""


def ler_familia(form):
    def inteiro(nome, minimo):
        try:
            return max(minimo, int(form.get(nome, minimo)))
        except ValueError:
            return minimo

    return {
        "responsavel": form.get("responsavel", "").strip(),
        "documento": form.get("documento", "").strip(),
        "telefone": form.get("telefone", "").strip(),
        "endereco": form.get("endereco", "").strip(),
        "bairro": form.get("bairro", "").strip(),
        "moradores": inteiro("moradores", 1),
        "criancas": inteiro("criancas", 0),
        "observacoes": form.get("observacoes", "").strip(),
    }
