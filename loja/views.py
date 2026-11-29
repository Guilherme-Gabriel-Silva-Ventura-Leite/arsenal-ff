"""Páginas da loja e carrinho mantido exclusivamente na sessão Django."""
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
import random
import unicodedata
from decimal import Decimal
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .models import Produto, CATEGORIAS
from .forms import FinalizarForm, ProdutoForm
from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string
import time

def normalizar(texto):
    # NFD separa acentos; casefold evita diferenças entre letras maiúsculas.
    return "".join(c for c in unicodedata.normalize("NFD", texto) if not unicodedata.combining(c)).casefold()


def index(request):
    todos = list(Produto.objects.all())
    nomes = ["AK47", "M4A1", "MP40", "M1887", "AWM"]
    produtos = [p for p in todos if p.nome in nomes]
    produtos.sort(key=lambda p: nomes.index(p.nome))

    por_nome = {normalizar(p.nome): p for p in todos}

    def montar_selecao(lista_cfg):
        selecionadas = []
        usados_ids = set()
        for nome_arma, funcao in lista_cfg:
            item = por_nome.get(normalizar(nome_arma))
            if item and item.pk not in usados_ids:
                selecionadas.append({"produto": item, "funcao": funcao})
                usados_ids.add(item.pk)
        if len(selecionadas) < 4:
            for p in todos:
                if p.pk not in usados_ids:
                    selecionadas.append({"produto": p, "funcao": p.get_subcategoria_display().upper()})
                    usados_ids.add(p.pk)
                if len(selecionadas) == 4:
                    break
        return selecionadas

    config_promos = [
        ("SCAR", 20, "MAIS VENDIDA"),
        ("UMP", 25, "RUSH TÁTICO"),
        ("Kar98k", 25, "ALTA PRECISÃO"),
        ("Desert Eagle", 20, "OFERTA RELÂMPAGO"),
    ]
    promocoes = []
    for nome_promo, desconto, selo in config_promos:
        item = por_nome.get(normalizar(nome_promo))
        if item:
            fator = Decimal(100 - desconto) / Decimal(100)
            preco_antigo = (item.preco / fator).quantize(Decimal("0.01"))
            promocoes.append({
                "produto": item,
                "desconto": desconto,
                "selo": selo,
                "preco_antigo": f"{preco_antigo:.2f}".replace(".", ","),
            })

    if len(promocoes) < 4:
        usados = {p.pk for p in produtos} | {x["produto"].pk for x in promocoes}
        for p in todos:
            if p.pk not in usados:
                preco_antigo = (p.preco / Decimal("0.80")).quantize(Decimal("0.01"))
                promocoes.append({
                    "produto": p,
                    "desconto": 20,
                    "selo": "OFERTA",
                    "preco_antigo": f"{preco_antigo:.2f}".replace(".", ","),
                })
            if len(promocoes) == 4:
                break

    modos = [
        {
            "id": "battle-royale",
            "titulo": "BATTLE ROYALE",
            "descricao": "Sobreviva à zona. Domine o mapa. Seja o último de pé.",
            "tag": "ESTRATÉGIA + SOBREVIVÊNCIA",
            "resumo": "Combinação equilibrada para rotações longas, trocas em campo aberto e fechamento de safe.",
            "armas": montar_selecao([
                ("Groza", "ASSALTO · MÉDIA/LONGA"),
                ("AWM", "PRECISÃO · LONGO ALCANCE"),
                ("M1887", "DEFESA · CURTO ALCANCE"),
                ("Panela", "PROTEÇÃO · CORPO A CORPO"),
            ]),
        },
        {
            "id": "contra-squad",
            "titulo": "CONTRA SQUAD",
            "descricao": "Trocas rápidas. Decisões certeiras. Cada round importa.",
            "tag": "VELOCIDADE + PRECISÃO",
            "resumo": "Alto poder de explosão e cadência para rounds curtos, economia e confrontos diretos.",
            "armas": montar_selecao([
                ("MP40", "RUSH · CADÊNCIA MÁXIMA"),
                ("M1887", "IMPACTO · DOIS TIROS"),
                ("Águia do Deserto", "ROUND ECONÔMICO · PRECISÃO"),
                ("UMP", "MOBILIDADE · PENETRAÇÃO"),
            ]),
        },
        {
            "id": "jogo-em-equipe",
            "titulo": "JOGO EM EQUIPE",
            "descricao": "Quatro estilos. Um objetivo. O arsenal que completa seu squad.",
            "tag": "SINERGIA + PODER DE FOGO",
            "resumo": "Cada integrante assume um papel tático para pressionar, dar cobertura e avançar juntos.",
            "armas": montar_selecao([
                ("M249", "SUPRESSÃO · QUEBRA DE GEL"),
                ("M82B", "SUPORTE · COBERTURA"),
                ("SCAR", "FLANCO · VERSATILIDADE"),
                ("MAG-7", "LINHA DE FRENTE · RUSH"),
            ]),
        },
    ]

    return render(
        request,
        "loja/index.html",
        {
            "produtos": produtos,
            "ak47": next((p for p in produtos if p.nome == "AK47"), None),
            "promocoes": promocoes,
            "modos": modos,
        },
    )


def catalogo(request):
    q = request.GET.get("q", "").strip()
    produtos = list(Produto.objects.all())
    if q:
        termo = normalizar(q)
        produtos = [p for p in produtos if termo in normalizar(f"{p.nome} {p.subcategoria} {p.get_subcategoria_display()} {p.descricao}")]
    # Só envia categorias com produtos; o estado vazio é tratado no HTML.
    grupos = [{"id": chave, "nome": nome, "produtos": [p for p in produtos if p.subcategoria == chave]} for chave, nome in CATEGORIAS]
    grupos = [g for g in grupos if g["produtos"]]
    return render(request, "loja/catalogo.html", {"grupos": grupos, "q": q, "quantidade": len(produtos)})


def produto(request, produto_id):
    item = get_object_or_404(Produto, pk=produto_id)
    parecidas = Produto.objects.filter(subcategoria=item.subcategoria).exclude(pk=item.pk)[:4]
    return render(request, "loja/produto.html", {"produto": item, "parecidas": parecidas})


def montar_carrinho(request):
    # Preços sempre vêm do banco, nunca de campos manipuláveis do formulário.
    sessao = request.session.get("carrinho", {})
    produtos = Produto.objects.filter(pk__in=sessao.keys())
    itens = []
    for p in produtos:
        quantidade = int(sessao.get(str(p.pk), 0))
        if quantidade > 0:
            itens.append({"produto": p, "quantidade": quantidade, "subtotal": p.preco * quantidade})
    return itens, sum((i["subtotal"] for i in itens), Decimal("0.00"))


def carrinho(request):
    itens, total = montar_carrinho(request)
    return render(request, "loja/carrinho.html", {"itens": itens, "total": total, "form": FinalizarForm()})


@require_POST
def adicionar(request, produto_id):
    # Somente POST pode alterar a sessão; o middleware verifica o token CSRF.
    item = get_object_or_404(Produto, pk=produto_id)
    try:
        quantidade = max(1, int(request.POST.get("quantidade", "1")))
    except (TypeError, ValueError):
        quantidade = 1
    carrinho = request.session.get("carrinho", {}).copy()
    chave = str(item.pk)
    carrinho[chave] = carrinho.get(chave, 0) + quantidade
    request.session["carrinho"] = carrinho
    return redirect("loja:carrinho")


def diminuir(request, produto_id):
    """Diminui 1 unidade do produto no carrinho ou remove se chegar a zero."""
    if request.method == "POST":
        carrinho = request.session.get("carrinho", {})
        chave = str(produto_id)
        if chave in carrinho:
            if carrinho[chave] > 1:
                carrinho[chave] -= 1
            else:
                del carrinho[chave]
            request.session["carrinho"] = carrinho
            request.session.modified = True
    return redirect("loja:carrinho")


@require_POST
def remover(request, produto_id):
    # Copiar e reatribuir o dicionário garante que Django salve a alteração.
    carrinho = request.session.get("carrinho", {}).copy()
    carrinho.pop(str(produto_id), None)
    request.session["carrinho"] = carrinho
    return redirect("loja:carrinho")


@require_POST
def finalizar(request):
    itens, total = montar_carrinho(request)
    if not itens:
        return redirect("loja:carrinho")
    form = FinalizarForm(request.POST)
    if not form.is_valid():
        return render(request, "loja/carrinho.html", {"itens": itens, "total": total, "form": form}, status=400)
    # Exibe os contatos apenas na sessão do próprio visitante, sem enviar mensagens.
    request.session["pedido"] = {
        "codigo": f"#FF-{random.randint(1000, 9999)}",
        "nome": form.cleaned_data["nome"],
        "whatsapp": form.cleaned_data["whatsapp"],
        "total": str(total),
        "itens": [
            {
                "nome": i["produto"].nome,
                "categoria": i["produto"].subcategoria,
                "quantidade": i["quantidade"],
                "subtotal": str(i["subtotal"]),
            }
            for i in itens
        ],
    }
    request.session["carrinho"] = {}
    return redirect("loja:obrigado")


def obrigado(request):
    pedido = request.session.get("pedido")
    if not pedido:
        return redirect("loja:catalogo")
    return render(request, "loja/obrigado.html", {"pedido": pedido})

def login_view(request):
    if request.user.is_authenticated:
        return redirect("loja:index")

    erro = None
    if request.method == "POST":
        identificador = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")

        user = authenticate(request, username=identificador, password=password)
        if user is None:
            for candidato in User.objects.filter(email__iexact=identificador):
                user = authenticate(request, username=candidato.username, password=password)
                if user is not None:
                    break

        if user is not None:
            login(request, user)
            request.session["cliente_nome"] = user.first_name or user.username
            messages.success(request, f"Bem-vindo de volta, {user.first_name or user.username}!")
            return redirect("loja:index")

        erro = "E-mail ou senha inválidos."

    return render(request, "loja/login.html", {"erro": erro})

def _enviar_codigo_verificacao(nome, email, codigo):
    mensagem_texto = (
        f"Olá, {nome}!\n\n"
        f"Seu código de verificação para ativar a conta no Arsenal FF é: {codigo}\n\n"
        f"Se você não solicitou este cadastro, ignore este e-mail.\n"
        f"— Equipe Arsenal FF"
    )
    mensagem_html = render_to_string(
        "loja/email_codigo_cadastro.html",
        {"nome": nome, "codigo": codigo},
    )
    send_mail(
        subject=f"[ARSENAL FF] Seu código de ativação: {codigo}",
        message=mensagem_texto,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[email],
        html_message=mensagem_html,
        fail_silently=False,
    )

COOLDOWN_CODIGO_SEGUNDOS = 7


def cadastro_view(request):
    if request.user.is_authenticated:
        return redirect("loja:index")

    erro = None

    if request.method == "POST":
        nome = request.POST.get("nome", "").strip()
        email = request.POST.get("email", "").strip().lower()
        password = request.POST.get("password", "")
        confirmar = request.POST.get("confirmar_password", "")

        if not nome or not email or not password:
            erro = "Preencha nome, e-mail e senha."
        elif password != confirmar:
            erro = "As senhas não conferem."
        elif User.objects.filter(email__iexact=email).exists():
            erro = "Já existe uma conta cadastrada com este e-mail."
        else:
            pendente_atual = request.session.get("cadastro_pendente")
            agora = time.time()
            if pendente_atual and pendente_atual.get("email") == email:
                restante = int(COOLDOWN_CODIGO_SEGUNDOS - (agora - pendente_atual.get("ultimo_envio", 0)))
                if restante > 0:
                    return redirect("loja:confirmar_cadastro")

            codigo = f"{random.randint(100000, 999999)}"
            try:
                _enviar_codigo_verificacao(nome, email, codigo)
                request.session["cadastro_pendente"] = {
                    "nome": nome,
                    "email": email,
                    "password": password,
                    "codigo": codigo,
                    "ultimo_envio": agora,
                }
                return redirect("loja:confirmar_cadastro")
            except Exception as e:
                erro = f"Erro técnico ao enviar e-mail: {e}"

    return render(request, "loja/cadastro.html", {"erro": erro})


def confirmar_cadastro_view(request):
    pendente = request.session.get("cadastro_pendente")

    if not pendente and not request.session.get("cadastro_concluido_nome"):
        return redirect("loja:cadastro")

    status = "aguardando"
    mensagem_feedback = ""

    def calcular_restante():
        if not pendente:
            return 0
        decorrido = time.time() - pendente.get("ultimo_envio", 0)
        return max(0, int(COOLDOWN_CODIGO_SEGUNDOS - decorrido + 0.99))

    if request.method == "POST":
        acao = request.POST.get("acao", "confirmar")

        if acao == "sair":
            request.session.pop("cadastro_pendente", None)
            request.session.pop("cadastro_concluido_nome", None)
            messages.info(request, "Verificação de cadastro cancelada.")
            return redirect("loja:index")

        elif acao == "reenviar" and pendente:
            restante = calcular_restante()
            if restante > 0:
                status = "erro"
                mensagem_feedback = f"Aguarde {restante}s antes de solicitar um novo código."
            else:
                novo_codigo = f"{random.randint(100000, 999999)}"
                try:
                    _enviar_codigo_verificacao(pendente["nome"], pendente["email"], novo_codigo)
                    pendente["codigo"] = novo_codigo
                    pendente["ultimo_envio"] = time.time()
                    request.session["cadastro_pendente"] = pendente
                    request.session.modified = True
                    mensagem_feedback = f"Um novo código de 6 dígitos foi enviado para {pendente['email']}."
                except Exception:
                    status = "erro"
                    mensagem_feedback = "Não foi possível reenviar o código agora. Tente novamente."

        elif acao == "confirmar" and pendente:
            codigo_digitado = request.POST.get("codigo", "").strip()

            if codigo_digitado != pendente["codigo"]:
                status = "erro"
                mensagem_feedback = "Código incorreto! Confira os 6 dígitos enviados no seu e-mail e tente novamente."
            elif User.objects.filter(email__iexact=pendente["email"]).exists():
                request.session.pop("cadastro_pendente", None)
                status = "erro"
                mensagem_feedback = "Este e-mail já foi cadastrado anteriormente."
            else:
                email = pendente["email"]
                nome = pendente["nome"]
                base_user = email.split("@")[0][:24] or "operador"
                username = base_user
                contador = 1
                while User.objects.filter(username=username).exists():
                    username = f"{base_user[:20]}_{contador}"
                    contador += 1

                user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=pendente["password"],
                    first_name=nome,
                )
                request.session.pop("cadastro_pendente", None)
                login(request, user)
                request.session["cliente_nome"] = nome
                status = "sucesso"
                mensagem_feedback = f"E-mail verificado com sucesso! Bem-vindo ao Arsenal FF, {nome}."

    return render(
        request,
        "loja/confirmar_cadastro.html",
        {
            "status": status,
            "mensagem_feedback": mensagem_feedback,
            "email_pendente": pendente["email"] if pendente else "",
            "segundos_restantes": calcular_restante() if status != "sucesso" else 0,
        },
    )

def logout_view(request):
    logout(request)
    request.session.pop("cliente_nome", None)
    return redirect("loja:index")

def _verificar_admin(request):
    if not request.user.is_authenticated:
        messages.error(request, "Faça login com uma conta de administrador para acessar o painel.")
        return redirect("loja:login")
    if not request.user.is_staff:
        messages.error(request, "Acesso negado: sua conta não tem permissão de administrador.")
        return redirect("loja:index")
    return None


def painel_produtos(request):
    bloqueio = _verificar_admin(request)
    if bloqueio:
        return bloqueio

    q = request.GET.get("q", "").strip()
    categoria = request.GET.get("categoria", "").strip()

    produtos = list(Produto.objects.all())
    if categoria:
        produtos = [p for p in produtos if p.subcategoria == categoria]
    if q:
        termo = normalizar(q)
        produtos = [
            p for p in produtos
            if termo in normalizar(f"{p.nome} {p.subcategoria} {p.get_subcategoria_display()} {p.tipo_municao}")
        ]

    return render(
        request,
        "loja/painel_produtos.html",
        {
            "produtos": produtos,
            "categorias": CATEGORIAS,
            "q": q,
            "categoria_atual": categoria,
            "total_geral": Produto.objects.count(),
        },
    )


def painel_produto_criar(request):
    bloqueio = _verificar_admin(request)
    if bloqueio:
        return bloqueio

    form = ProdutoForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        produto = form.save()
        messages.success(request, f'Arma "{produto.nome}" cadastrada com sucesso!')
        return redirect("loja:painel_produtos")

    return render(
        request,
        "loja/painel_produto_form.html",
        {"form": form, "modo": "criar"},
    )


def painel_produto_editar(request, produto_id):
    bloqueio = _verificar_admin(request)
    if bloqueio:
        return bloqueio

    item = get_object_or_404(Produto, pk=produto_id)
    form = ProdutoForm(request.POST or None, instance=item)
    if request.method == "POST" and form.is_valid():
        produto = form.save()
        messages.success(request, f'Arma "{produto.nome}" atualizada com sucesso!')
        return redirect("loja:painel_produtos")

    return render(
        request,
        "loja/painel_produto_form.html",
        {"form": form, "modo": "editar", "produto": item},
    )

@require_POST
def painel_produto_excluir(request, produto_id):
    bloqueio = _verificar_admin(request)
    if bloqueio:
        return bloqueio

    item = get_object_or_404(Produto, pk=produto_id)
    nome = item.nome
    item.delete()
    messages.success(request, f'Arma "{nome}" removida do arsenal.')
    return redirect("loja:painel_produtos")

def admin_login_view(request):
    if request.user.is_authenticated and request.user.is_staff:
        return redirect("loja:painel_produtos")

    erro = None
    if request.method == "POST":
        identificador = request.POST.get("identificador", "").strip()
        password = request.POST.get("password", "")

        user = authenticate(request, username=identificador, password=password)
        if user is None:
            for candidato in User.objects.filter(email__iexact=identificador):
                user = authenticate(request, username=candidato.username, password=password)
                if user is not None:
                    break

        if user is not None:
            if not user.is_staff:
                erro = "Acesso negado: esta conta não possui permissão de administrador."
            else:
                login(request, user)
                request.session["cliente_nome"] = user.first_name or user.username
                messages.success(request, f"Acesso administrativo liberado, {user.first_name or user.username}.")
                return redirect("loja:painel_produtos")
        else:
            erro = "Credenciais de operador inválidas."

    return render(request, "loja/admin_login.html", {"erro": erro})


def _verificar_admin(request):
    if not request.user.is_authenticated:
        messages.error(request, "Faça login com uma conta de administrador para acessar o painel.")
        return redirect("loja:admin_login")
    if not request.user.is_staff:
        messages.error(request, "Acesso negado: sua conta de usuário não tem permissão de administrador.")
        return redirect("loja:index")
    return None

@require_POST
def finalizar(request):
    if not request.user.is_authenticated: return redirect("loja:login")
    itens, total = montar_carrinho(request)
    if not itens:
        return redirect("loja:carrinho")
    form = FinalizarForm(request.POST)
    if not form.is_valid():
        return render(request, "loja/carrinho.html", {"itens": itens, "total": total, "form": form}, status=400)

    pedido = {
        "codigo": f"#FF-{random.randint(1000, 9999)}",
        "nome": form.cleaned_data["nome"],
        "whatsapp": form.cleaned_data["whatsapp"],
        "total": f"{total:.2f}".replace(".", ","),
        "itens": [
            {
                "nome": i["produto"].nome,
                "categoria": i["produto"].subcategoria,
                "quantidade": i["quantidade"],
                "subtotal": f"{i['subtotal']:.2f}".replace(".", ","),
            }
            for i in itens
        ],
    }
    request.session["pedido"] = pedido
    request.session["carrinho"] = {}

    if request.user.is_authenticated and request.user.email:
        linhas_itens = "\n".join(
            f"- {i['quantidade']}x {i['nome']} (R$ {i['subtotal']})" for i in pedido["itens"]
        )
        mensagem_texto = (
            f"Olá, {pedido['nome']}!\n\n"
            f"Sua compra no Arsenal FF foi realizada com sucesso!\n"
            f"Código do pedido: {pedido['codigo']}\n\n"
            f"Itens adquiridos:\n{linhas_itens}\n\n"
            f"Total: R$ {pedido['total']}\n"
            f"WhatsApp informado: {pedido['whatsapp']}\n\n"
            f"— Equipe Arsenal FF"
        )
        mensagem_html = render_to_string(
            "loja/email_pedido_confirmado.html",
            {"pedido": pedido},
        )
        send_mail(
            subject=f"[ARSENAL FF] Compra confirmada — Pedido {pedido['codigo']}",
            message=mensagem_texto,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[request.user.email],
            html_message=mensagem_html,
            fail_silently=True,
        )

    return redirect("loja:obrigado")