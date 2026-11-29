"""Disponibiliza todos os campos do produto no painel /admin."""
from django.contrib import admin
from .models import Produto
# O professor pode editar preços, descrições e atributos sem alterar o código.
admin.site.register(Produto)
admin.site.site_header = "Administração Arsenal FF"
admin.site.site_title = "Arsenal FF"
