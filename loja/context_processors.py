"""Adiciona o contador do carrinho a todas as páginas da loja."""
def contador_carrinho(request):
    carrinho = request.session.get("carrinho", {})
    return {"total_itens_carrinho": sum(int(q) for q in carrinho.values())}
