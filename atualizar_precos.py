import os
import re
from decimal import Decimal
import django
from django.apps import apps
from django.db import models

# Detecta automaticamente o settings.py pelo manage.py
with open("manage.py", "r", encoding="utf-8") as f:
    conteudo_manage = f.read()
match_settings = re.search(r"['\"]([\w\.]+settings)['\"]", conteudo_manage)
settings_module = match_settings.group(1) if match_settings else "config.settings"

os.environ.setdefault("DJANGO_SETTINGS_MODULE", settings_module)
django.setup()

# Localiza automaticamente o model de armas/produtos no app 'loja'
modelo_alvo = None
campo_nome = None
campo_preco = None

for model in apps.get_app_config("loja").get_models():
    campos = {f.name: f for f in model._meta.get_fields()}
    nome_cand = next((c for c in ("nome", "titulo", "name") if c in campos), None)
    preco_cand = next((c for c in ("preco", "valor", "price") if c in campos), None)
    if nome_cand and preco_cand:
        modelo_alvo = model
        campo_nome = nome_cand
        campo_preco = preco_cand
        break

if not modelo_alvo:
    raise RuntimeError("Não foi possível encontrar o model de armas no app 'loja'.")

# Tabela base com preços bem variados por arma
TABELA_PRECOS = {
    # AR (Fuzis de Assalto)
    "famas": 245,
    "plasma": 260,
    "xm8": 275,
    "an94": 290,
    "m4a1": 310,
    "g36": 325,
    "scar": 340,
    "aug": 355,
    "m14": 370,
    "kingfisher": 385,
    "ak47": 410,
    "ak": 410,
    "parafal": 445,
    "groza": 495,

    # SMG (Submetralhadoras)
    "mac10": 175,
    "bizon": 190,
    "p90": 210,
    "mp5": 225,
    "ump": 250,
    "thompson": 270,
    "vector": 295,
    "mp40": 335,

    # SG (Espingardas)
    "spas12": 215,
    "mag-7": 240,
    "mag7": 240,
    "m1014": 280,
    "trogon": 330,
    "carga extra": 375,
    "m1887": 435,

    # DMR (Rifles de Atirador)
    "sks": 315,
    "carapina": 350,
    "woodpecker": 395,
    "ac80": 430,
    "svd": 475,

    # SNIPER (Rifles de Precisão)
    "vsk94": 420,
    "rifle de tratamento": 465,
    "kar98k": 510,
    "m82b": 615,
    "awm": 690,

    # LMG (Metralhadoras)
    "m60": 360,
    "kord": 425,
    "m249": 520,

    # PISTOLA
    "usp": 85,
    "pistola de tratamento": 110,
    "g18": 130,
    "m500": 155,
    "mini uzi": 180,
    "águia do deserto": 205,
    "aguia do deserto": 205,
    "desert eagle": 205,

    # ESPECIAL
    "besta": 530,
    "rgs50": 640,
    "m79": 780,

    # BRANCA
    "bastão": 65,
    "bastao": 65,
    "machete": 80,
    "foice": 95,
    "katana": 115,
    "panela": 140,
}

FAIXA_POR_CATEGORIA = {
    "BRANCA": 75,
    "PISTOLA": 120,
    "SMG": 220,
    "SG": 285,
    "AR": 320,
    "DMR": 365,
    "LMG": 400,
    "SNIPER": 520,
    "ESPECIAL": 620,
}

armas = list(modelo_alvo.objects.all().order_by("id"))
precos_usados = set()

for idx, arma in enumerate(armas):
    nome_raw = getattr(arma, campo_nome, "") or ""
    nome_chave = nome_raw.strip().lower()

    if nome_chave in TABELA_PRECOS:
        novo_valor = TABELA_PRECOS[nome_chave]
    else:
        # Fallback caso algum nome esteja escrito de forma diferente
        cat = str(getattr(arma, "categoria", "")).upper()
        base = next((v for k, v in FAIXA_POR_CATEGORIA.items() if k in cat), 260)
        dano = int(getattr(arma, "dano", 50) or 50)
        novo_valor = base + (dano % 90) + (idx * 5)

    # Garante que nenhuma arma repita exatamente o mesmo preço
    while novo_valor in precos_usados:
        novo_valor += 5
    precos_usados.add(novo_valor)

    antigo = getattr(arma, campo_preco)
    field_obj = modelo_alvo._meta.get_field(campo_preco)

    if isinstance(field_obj, models.IntegerField):
        valor_final = int(novo_valor)
    else:
        valor_final = Decimal(f"{novo_valor:.2f}")

    setattr(arma, campo_preco, valor_final)
    arma.save(update_fields=[campo_preco])
    print(f"{nome_raw:<22} | R$ {antigo} -> R$ {valor_final}")

print(f"\nTotal atualizado: {len(armas)} armas com preços únicos.")