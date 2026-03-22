from decimal import Decimal
from django.conf import settings
from .models import Product


class Cart:
    def __init__(self, request):
        self.session = request.session
        cart = self.session.get(settings.CART_SESSION_ID)
        if not cart:
            cart = self.session[settings.CART_SESSION_ID] = {}
        self.cart = cart

    # ── Mutators ──────────────────────────────────────────────────────────
    def add(self, product, quantity=1, override=False):
        pid = str(product.id)
        if pid not in self.cart:
            self.cart[pid] = {'quantity': 0, 'price': str(product.effective_price)}
        if override:
            self.cart[pid]['quantity'] = quantity
        else:
            self.cart[pid]['quantity'] += quantity
        self._save()

    def remove(self, product):
        pid = str(product.id)
        if pid in self.cart:
            del self.cart[pid]
            self._save()

    def clear(self):
        del self.session[settings.CART_SESSION_ID]
        self._save()

    def _save(self):
        self.session.modified = True

    # ── Iteration ─────────────────────────────────────────────────────────
    def __iter__(self):
        ids      = self.cart.keys()
        products = Product.objects.filter(id__in=ids)
        cart     = self.cart.copy()
        for product in products:
            cart[str(product.id)]['product'] = product
        for item in cart.values():
            item['price']       = Decimal(item['price'])
            item['total_price'] = item['price'] * item['quantity']
            yield item

    def __len__(self):
        return sum(item['quantity'] for item in self.cart.values())

    # ── Aggregates ────────────────────────────────────────────────────────
    def get_total_price(self):
        return sum(Decimal(v['price']) * v['quantity'] for v in self.cart.values())