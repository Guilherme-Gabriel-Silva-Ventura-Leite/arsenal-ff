from django.urls import path
from . import views

app_name = "loja"

urlpatterns = [
    path("", views.index, name="index"),
    path("catalogo/", views.catalogo, name="catalogo"),
    path("produto/<int:produto_id>/", views.produto, name="produto"),
    path("carrinho/", views.carrinho, name="carrinho"),
    path("carrinho/adicionar/<int:produto_id>/", views.adicionar, name="adicionar"),
    path("carrinho/diminuir/<int:produto_id>/", views.diminuir, name="diminuir"),
    path("carrinho/remover/<int:produto_id>/", views.remover, name="remover"),
    path("carrinho/finalizar/", views.finalizar, name="finalizar"),
    path("obrigado/", views.obrigado, name="obrigado"),
    path("entrar/", views.login_view, name="login"),
    path("cadastro/", views.cadastro_view, name="cadastro"),
    path("entrar/", views.login_view, name="login"),
    path("cadastro/", views.cadastro_view, name="cadastro"),
    path("cadastro/confirmar/", views.confirmar_cadastro_view, name="confirmar_cadastro"),
    path("sair/", views.logout_view, name="logout"),
    path("sair/", views.logout_view, name="logout"),
    path("painel/entrar/", views.admin_login_view, name="admin_login"),
    path("painel/", views.painel_produtos, name="painel_produtos"),
    path("painel/novo/", views.painel_produto_criar, name="painel_produto_criar"),
    path("painel/editar/<int:produto_id>/", views.painel_produto_editar, name="painel_produto_editar"),
    path("painel/excluir/<int:produto_id>/", views.painel_produto_excluir, name="painel_produto_excluir"),
]
