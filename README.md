<div align="center">

# ARSENAL FF
**Um arsenal de possibilidades. Uma só missão: vencer.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.2-092E20?style=for-the-badge&logo=django&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![Status](https://img.shields.io/badge/Status-Conclu%C3%ADdo-FF9F1C?style=for-the-badge)

</div>

Loja virtual acadêmica desenvolvida em **Python** e **Django**, inspirada no universo de **Free Fire**. O sistema simula um e-commerce completo com catálogo de 53 armamentos fictícios distribuídos em 9 categorias, autenticação em duas etapas via e-mail, carrinho persistente em sessão, comprovantes de compra em HTML e painel administrativo próprio.

> **Aviso Legal:** Projeto estritamente acadêmico. Não realiza venda de armas reais, transações financeiras nem envio automático de mensagens via WhatsApp. Sem vínculo ou afiliação à Garena.

---

## Principais Funcionalidades

* **Catálogo Completo (53 Armas em 9 Categorias):** Fuzis de Assalto, Submetralhadoras, Espingardas, Rifles de Precisão, Metralhadoras, Pistolas, Armas Brancas, Lançadores e Arremessáveis.
* **Busca Inteligente & Recomendações:** Pesquisa insensível a acentos por nome, categoria ou descrição, além de sugestão automática de armamentos relacionados.
* **Cadastro com Verificação em Duas Etapas (`/cadastro/confirmar/`):** Envio de código de 6 dígitos por e-mail com trava anti-spam de 7 segundos antes da ativação da conta.
* **Carrinho & Checkout com Comprovante Automático:** Cálculo de preços validado diretamente no servidor e envio automático do recibo formatado em HTML para o e-mail da conta logada.
* **Gestão Administrativa Separada:** Fluxos independentes para clientes (`/entrar/`) e administradores (`/painel/entrar/` e `/admin/`).

---

## Rotas Principais

| Rota | Acesso | Descrição |
| :--- | :--- | :--- |
| `/` | Público | Vitrine principal com destaques e filtros por categoria |
| `/cadastro/` | Público | Criação de conta de operador |
| `/cadastro/confirmar/` | Sessão | Validação do código de 6 dígitos enviado por e-mail |
| `/entrar/` | Público | Login de clientes |
| `/carrinho/` | Público | Resumo do loadout e finalização do pedido |
| `/painel/entrar/` | Restrito | Autenticação exclusiva para administradores da loja |
| `/admin/` | Superuser | Painel nativo do Django para gestão completa do banco |

---

## Instalação e Execução Local

### 1. Clone o repositório
```bash
git clone [https://github.com/Guilherme-Gabriel-Silva-Ventura-Leite/arsenal-ff.git](https://github.com/Guilherme-Gabriel-Silva-Ventura-Leite/arsenal-ff.git)
cd arsenal-ff
