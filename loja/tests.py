"""Testes de comportamento para a apresentação acadêmica."""
from decimal import Decimal
from django.test import TestCase, Client
from django.urls import reverse
from django.core.management import call_command
from django.contrib import admin
from .models import Produto

class ArsenalTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('popular_catalogo', verbosity=0)

    def test_53_produtos(self):
        self.assertEqual(Produto.objects.count(), 53)

    def test_nove_categorias(self):
        self.assertEqual(Produto.objects.values('subcategoria').distinct().count(), 9)

    def test_cinco_destaques(self):
        resposta = self.client.get(reverse('loja:index'))
        self.assertEqual([p.nome for p in resposta.context['produtos']], ['AK47', 'M4A1', 'MP40', 'M1887', 'AWM'])

    def test_precos_excecoes(self):
        for nome, preco in [('AK47',320),('M4A1',450),('XM8',280),('M1887',410)]:
            with self.subTest(nome=nome):
                self.assertEqual(Produto.objects.get(nome=nome).preco, Decimal(preco))

    def test_precos_base(self):
        for cat, preco in [('ar',300),('smg',250),('sg',280),('dmr',350),('sniper',400),('lmg',320),('pistola',120),('especial',380),('branca',60)]:
            with self.subTest(cat=cat):
                itens = Produto.objects.filter(subcategoria=cat).exclude(nome__in=['AK47','M4A1','XM8','M1887'])
                self.assertTrue(itens.exists())
                self.assertTrue(all(p.preco == Decimal(preco) for p in itens))

    def test_idempotencia(self):
        antes = list(Produto.objects.values_list('id', flat=True))
        call_command('popular_catalogo', verbosity=0)
        self.assertEqual(list(Produto.objects.values_list('id', flat=True)), antes)

    def test_busca_nome_sem_acentos(self):
        resposta = self.client.get(reverse('loja:catalogo'), {'q':'AGUIA DO DESERTO'})
        self.assertEqual(resposta.context['quantidade'], 1)
        self.assertEqual(resposta.context['grupos'][0]['produtos'][0].nome, 'Águia do Deserto (Desert Eagle)')

    def test_busca_subcategoria(self):
        resposta = self.client.get(reverse('loja:catalogo'), {'q':'ESPINGARDAS'})
        self.assertEqual(resposta.context['quantidade'], 6)
        self.assertEqual(len(resposta.context['grupos']), 1)

    def test_busca_descricao(self):
        resposta = self.client.get(reverse('loja:catalogo'), {'q':'RAINHA INDISCUTIVEL'})
        self.assertEqual(resposta.context['grupos'][0]['produtos'][0].nome, 'MP40')

    def test_busca_vazia_oculta_categorias(self):
        resposta = self.client.get(reverse('loja:catalogo'), {'q':'xyz-inexistente'})
        self.assertEqual(resposta.context['grupos'], [])
        self.assertEqual(resposta.context['quantidade'], 0)

    def test_atributos_completos(self):
        for p in Produto.objects.all():
            p.full_clean()
            self.assertEqual(len(p.atributos), 5)
            self.assertTrue(all(0 <= v <= 100 for _,v in p.atributos))
            self.assertTrue(p.distancia_ideal and p.tipo_municao and p.dica_tatica)

    def test_recomendacoes(self):
        p = Produto.objects.get(nome='AK47')
        resposta = self.client.get(reverse('loja:produto', args=[p.pk]))
        lista = list(resposta.context['parecidas'])
        self.assertEqual(len(lista), 4)
        self.assertTrue(all(x.pk != p.pk and x.subcategoria == p.subcategoria for x in lista))

    def test_admin_registrado(self):
        self.assertTrue(admin.site.is_registered(Produto))

    def test_sessao_quantidade_e_contador(self):
        p = Produto.objects.get(nome='AK47')
        self.client.post(reverse('loja:adicionar', args=[p.pk]), {'quantidade':'2'})
        self.assertEqual(self.client.session['carrinho'], {str(p.pk):2})
        resposta = self.client.get(reverse('loja:carrinho'))
        self.assertEqual(resposta.context['total_itens_carrinho'], 2)
        self.assertEqual(resposta.context['total'], Decimal('640'))

    def test_remover(self):
        p = Produto.objects.get(nome='AK47')
        self.client.post(reverse('loja:adicionar', args=[p.pk]))
        self.client.post(reverse('loja:remover', args=[p.pk]))
        self.assertEqual(self.client.session['carrinho'], {})

    def test_finalizacao(self):
        p = Produto.objects.get(nome='AK47')
        self.client.post(reverse('loja:adicionar', args=[p.pk]), {'quantidade':'2'})
        resposta = self.client.post(reverse('loja:finalizar'), {'nome':'Guilherme Teste', 'whatsapp':'11999991234'}, follow=True)
        self.assertEqual(resposta.context['pedido']['nome'], 'Guilherme Teste')
        self.assertEqual(resposta.context['pedido']['whatsapp'], '11999991234')
        self.assertEqual(Decimal(resposta.context['pedido']['total']), Decimal('640'))
        self.assertEqual(self.client.session['carrinho'], {})

    def test_contato_invalido_nao_finaliza(self):
        p = Produto.objects.get(nome='AK47')
        self.client.post(reverse('loja:adicionar', args=[p.pk]))
        resposta = self.client.post(reverse('loja:finalizar'), {'nome':'Teste', 'whatsapp':'abc'})
        self.assertEqual(resposta.status_code, 400)
        self.assertEqual(self.client.session['carrinho'], {str(p.pk):1})

    def test_carrinho_vazio_nao_finaliza(self):
        self.assertRedirects(self.client.post(reverse('loja:finalizar')), reverse('loja:carrinho'))

    def test_endpoints_post_e_csrf(self):
        p = Produto.objects.get(nome='AK47')
        for nome, args in [('adicionar',[p.pk]),('remover',[p.pk]),('finalizar',[])]:
            with self.subTest(nome=nome):
                self.assertEqual(self.client.get(reverse('loja:'+nome,args=args)).status_code,405)
                seguro=Client(enforce_csrf_checks=True)
                self.assertEqual(seguro.post(reverse('loja:'+nome,args=args)).status_code,403)
