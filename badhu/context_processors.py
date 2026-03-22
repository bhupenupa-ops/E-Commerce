from .models import Category
from .cart import Cart


def cart_context(request):
    return {'cart': Cart(request)}


def categories_context(request):
    return {'nav_categories': Category.objects.filter(is_active=True)}