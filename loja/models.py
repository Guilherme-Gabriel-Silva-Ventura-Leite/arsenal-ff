"""Cada produto representa um item fictício do universo Free Fire."""
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

CATEGORIAS = [("ar", "Fuzis de Assalto"), ("smg", "Submetralhadoras"), ("sg", "Espingardas"), ("dmr", "Fuzis de Atirador"), ("sniper", "Rifles de Precisão"), ("lmg", "Metralhadoras Leves"), ("pistola", "Pistolas"), ("especial", "Lançadores e Especiais"), ("branca", "Armas Brancas")]

def atributo():
    # Validadores tornam explícito o intervalo de 0 a 100 das barras.
    return models.PositiveSmallIntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)])

class Produto(models.Model):
    # Nome único permite popular novamente sem duplicar produtos.
    nome = models.CharField(max_length=100, unique=True)
    subcategoria = models.CharField(max_length=20, choices=CATEGORIAS)
    descricao = models.TextField()
    preco = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    dano = atributo()
    alcance = atributo()
    cadencia = atributo()
    precisao = atributo()
    carregador = atributo()
    distancia_ideal = models.CharField(max_length=10, choices=[("Curta", "Curta"), ("Média", "Média"), ("Longa", "Longa")])
    tipo_municao = models.CharField(max_length=80)
    dica_tatica = models.TextField()
    imagem = models.CharField(max_length=160)
    destaque = models.BooleanField(default=False)

    class Meta:
        ordering = ["id"]
        verbose_name = "Produto"

    def __str__(self):
        return self.nome

    @property
    def atributos(self):
        # A lista simplifica a repetição das barras no template.
        return [("Dano", self.dano), ("Alcance", self.alcance), ("Cadência", self.cadencia), ("Precisão", self.precisao), ("Carregador", self.carregador)]