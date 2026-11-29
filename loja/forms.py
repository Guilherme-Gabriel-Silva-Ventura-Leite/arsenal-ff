"""Validação dos dados de contato do pedido acadêmico."""
from django import forms
from .models import Produto


class FinalizarForm(forms.Form):
    nome = forms.CharField(
        max_length=100,
        label="Seu nome",
        widget=forms.TextInput(attrs={"placeholder": "Como podemos te chamar?", "autocomplete": "name"}),
    )
    whatsapp = forms.RegexField(
        regex=r"^[+() 0-9-]{10,20}$",
        label="WhatsApp",
        error_messages={"invalid": "Informe o telefone com DDD."},
        widget=forms.TextInput(attrs={"type": "tel", "placeholder": "(11) 99999-9999", "autocomplete": "tel"}),
    )


class ProdutoForm(forms.ModelForm):
    class Meta:
        model = Produto
        fields = [
            "nome",
            "subcategoria",
            "preco",
            "distancia_ideal",
            "tipo_municao",
            "imagem",
            "dano",
            "alcance",
            "cadencia",
            "precisao",
            "carregador",
            "descricao",
            "dica_tatica",
            "destaque",
        ]
        widgets = {
            "nome": forms.TextInput(attrs={"placeholder": "Ex.: AK47"}),
            "preco": forms.NumberInput(attrs={"step": "0.01", "min": "0", "placeholder": "410.00"}),
            "tipo_municao": forms.TextInput(attrs={"placeholder": "Ex.: Munição AR"}),
            "imagem": forms.TextInput(attrs={"placeholder": "Ex.: loja/img/ak47.jpg"}),
            "dano": forms.NumberInput(attrs={"min": "0", "max": "100"}),
            "alcance": forms.NumberInput(attrs={"min": "0", "max": "100"}),
            "cadencia": forms.NumberInput(attrs={"min": "0", "max": "100"}),
            "precisao": forms.NumberInput(attrs={"min": "0", "max": "100"}),
            "carregador": forms.NumberInput(attrs={"min": "0", "max": "100"}),
            "descricao": forms.Textarea(attrs={"rows": 3, "placeholder": "Descrição geral da arma..."}),
            "dica_tatica": forms.Textarea(attrs={"rows": 3, "placeholder": "Dica de uso em combate..."}),
        }