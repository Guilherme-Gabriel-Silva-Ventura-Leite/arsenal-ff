# Arsenal FF — Projeto acadêmico Django

Loja conceito de **itens virtuais fictícios de Free Fire**. Não realiza venda de armas reais, pagamentos nem envio de WhatsApp. Sem afiliação à Garena.

## Requisitos
Python 3.10 ou superior e pip. Projeto testado com Django 5.2 e SQLite.

## Instalação
Extraia o ZIP. A pasta `loja-django/` contém `manage.py`, `config/` e `loja/`. Se já tem o diretório acadêmico, faça backup e substitua `config/` e `loja/`, copiando também `manage.py` e `requirements.txt`. Não sobrescreva um banco com dados pessoais; o comando de catálogo atualiza pelo nome.

```bash
cd loja-django
python -m venv .venv
```

Ative no Windows: `.venv\Scripts\activate`. No macOS/Linux: `source .venv/bin/activate`.

```bash
python -m pip install -r requirements.txt
python manage.py makemigrations loja
python manage.py migrate
python manage.py popular_catalogo
python manage.py createsuperuser
python manage.py runserver
```

Abra http://127.0.0.1:8000/ e http://127.0.0.1:8000/admin/. Defina seu próprio usuário e senha com `createsuperuser`; não há credenciais padrão.

## Banco e repetição do catálogo
O `db.sqlite3` será criado automaticamente com `migrate`; não é distribuído com contas ou sessões. A migração inicial está incluída: `makemigrations` pode informar que não há mudanças, o que é normal. `popular_catalogo` usa `update_or_create` e pode ser executado repetidamente sem duplicação. Atenção: executar o comando novamente restaura os preços e atributos do briefing, inclusive alterações feitas no admin.

## Organização
- `config/`: configuração, URLs raiz, entradas WSGI/ASGI.
- `loja/models.py`: produto com campos técnicos e preços.
- `loja/views.py`: catálogo, pesquisa sem acentos, detalhe e carrinho na sessão.
- `loja/urls.py`: namespace `loja` e URLs nomeadas.
- `loja/admin.py`: `admin.site.register(Produto)`.
- `loja/templates/loja/`: páginas semânticas comentadas, partials e CSRF em POST.
- `loja/static/loja/css/estilo.css`: CSS puro externo e adaptável ao celular.
- `loja/static/loja/img/`: nove capas ilustradas originais, destaque e favicon.
- `loja/management/commands/popular_catalogo.py`: 53 produtos.

As ilustrações identificam categorias, não cada modelo individual. As barras de 0 a 100 e dicas são dados ilustrativos acadêmicos, não estatísticas oficiais. Carregador é representado na escala técnica solicitada de 0 a 100.

## Testes
```bash
python manage.py test loja
python manage.py check
```

Testes verificam 53 produtos, nove categorias, cinco destaques, preços, busca por nome/categoria/descrição, idempotência, intervalo dos atributos, recomendação, sessão, CSRF, contato e carrinho vazio após finalizar.

## Segurança
Todos os endpoints de alteração são POST com CSRF. Os contatos permanecem apenas na sessão do visitante e não são enviados. O preço é lido no servidor a partir do banco. A chave de desenvolvimento é gerada localmente em `.local-secret-key`, fora do ZIP. Para produção, defina `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0`, `DJANGO_ALLOWED_HOSTS`, use HTTPS, cookies seguros e um servidor adequado; `runserver` é somente desenvolvimento.

A prévia Lovable é uma demonstração em React; o projeto entregue aqui executa a arquitetura Python/Django/SQLite solicitada, localmente.
