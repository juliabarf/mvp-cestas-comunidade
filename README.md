# Cestas da Comunidade

Sistema simples para cadastrar as famílias atendidas por um projeto de cestas
básicas e registrar cada entrega. Feito para ser fácil de rodar e de manter por
voluntários.

## O que ele faz

- Cadastro de famílias (responsável, contato, endereço, número de moradores e crianças)
- Busca por nome, bairro ou telefone
- Registro do histórico de cestas entregues a cada família
- Marcar famílias como inativas sem perder o histórico
- Relatório mensal de cestas entregues por bairro
- Exportação da lista em CSV (abre no Excel e no Google Planilhas)
- Acesso protegido por senha

## Como rodar

Requer Python 3.10 ou superior.

```bash
python -m venv .venv
source .venv/bin/activate        # no Windows: .venv\Scripts\activate
pip install -r requirements.txt

export APP_PASSWORD="escolha-uma-senha"     # no Windows: set APP_PASSWORD=...
export SECRET_KEY="uma-frase-longa-e-aleatoria"
python app.py
```

Abra http://127.0.0.1:5000 e entre com a senha definida. Se `APP_PASSWORD`
não for definida, a senha padrão é `cestas123`. **Troque antes de usar com
dados reais.**

Os dados ficam no arquivo `cestas.db` (SQLite), criado automaticamente.
Faça cópias dele com frequência.

## Testes

```bash
pip install -r requirements-dev.txt
pytest
```

Os testes usam um banco temporário e não mexem no seu `cestas.db`. Eles também
rodam automaticamente no GitHub a cada push (aba Actions).

## Privacidade (LGPD)

O sistema guarda dados pessoais de pessoas em situação de vulnerabilidade.

- Colete só o necessário. O campo de documento é opcional.
- Não publique o arquivo `cestas.db` nem o CSV exportado (o `.gitignore` já bloqueia `*.db`).
- Limite quem conhece a senha e troque-a quando um voluntário sair.
- Se for colocar na internet, use HTTPS.

## Segurança

- Proteção contra CSRF em todos os formulários que alteram dados
- Senha comparada em tempo constante; sessão renovada no login
- Cookie de sessão `HttpOnly` e `SameSite=Lax` (defina `COOKIE_SEGURO=1` ao usar HTTPS)
- Consultas SQL parametrizadas e HTML escapado automaticamente nos templates
- Datas validadas e tamanho dos campos limitado
- Aviso no log quando a senha ou a chave padrão estão em uso

## Estrutura

```
app.py            rotas
db.py             conexão com o SQLite e schema
validacao.py      leitura e validação dos formulários
seguranca.py      CSRF, sessão e avisos de configuração
templates/        páginas HTML
static/style.css  estilos
tests/            testes automatizados (pytest)
```

## Ideias para evoluir

- Vários usuários com login individual
- Controle de estoque de cestas
- Lista de espera

## Licença

MIT
