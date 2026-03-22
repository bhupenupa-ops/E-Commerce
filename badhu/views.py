"""
badhu/views.py  — All project views in one file.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.conf import settings
from django.db.models import Q
from django.db import transaction

from .models import Category, Product, Review, Order, OrderItem, Wishlist, UserProfile
from .form import (
    CartAddForm, OrderCreateForm, ReviewForm,
    RegisterForm, UserEditForm, ProfileEditForm,
)
from .cart import Cart


# ════════════════════════════════════════════════════════════════════════════
#  STORE / BROWSING
# ════════════════════════════════════════════════════════════════════════════

def home(request):
    featured   = Product.objects.filter(is_active=True, is_featured=True)[:8]
    newest     = Product.objects.filter(is_active=True).order_by('-created_at')[:8]
    categories = Category.objects.filter(is_active=True)[:6]
    return render(request, 'home.html', {
        'featured':   featured,
        'newest':     newest,
        'categories': categories,
    })


def product_list(request):
    products = Product.objects.filter(is_active=True)

    # Search
    q = request.GET.get('q', '').strip()
    if q:
        products = products.filter(
            Q(name__icontains=q) |
            Q(description__icontains=q) |
            Q(category__name__icontains=q)
        )

    # Sort
    sort = request.GET.get('sort', '-created_at')
    sort_options = {
        'newest':     '-created_at',
        'oldest':     'created_at',
        'price_asc':  'price',
        'price_desc': '-price',
        'name':       'name',
    }
    products = products.order_by(sort_options.get(sort, '-created_at'))

    # Price range
    min_p = request.GET.get('min_price')
    max_p = request.GET.get('max_price')
    if min_p:
        products = products.filter(price__gte=min_p)
    if max_p:
        products = products.filter(price__lte=max_p)

    paginator = Paginator(products, settings.PRODUCTS_PER_PAGE)
    page_obj  = paginator.get_page(request.GET.get('page'))

    return render(request, 'product_list.html', {
        'page_obj': page_obj,
        'query':    q,
        'sort':     sort,
    })


def product_list_by_category(request, slug):
    category = get_object_or_404(Category, slug=slug, is_active=True)
    products = Product.objects.filter(category=category, is_active=True)

    paginator = Paginator(products, settings.PRODUCTS_PER_PAGE)
    page_obj  = paginator.get_page(request.GET.get('page'))

    return render(request, 'product_list.html', {
        'category': category,
        'page_obj': page_obj,
    })


def product_detail(request, id, slug):
    product  = get_object_or_404(Product, id=id, slug=slug, is_active=True)
    reviews  = product.reviews.select_related('user').all()
    related  = Product.objects.filter(
        category=product.category, is_active=True
    ).exclude(id=product.id)[:4]

    cart_form   = CartAddForm()
    review_form = ReviewForm()
    user_reviewed = (
        reviews.filter(user=request.user).exists()
        if request.user.is_authenticated else False
    )

    # Is product in user's wishlist?
    in_wishlist = False
    if request.user.is_authenticated:
        wl, _ = Wishlist.objects.get_or_create(user=request.user)
        in_wishlist = wl.products.filter(id=product.id).exists()

    return render(request, 'product_detail.html', {
        'product':       product,
        'reviews':       reviews,
        'related':       related,
        'cart_form':     cart_form,
        'review_form':   review_form,
        'user_reviewed': user_reviewed,
        'in_wishlist':   in_wishlist,
    })


# ════════════════════════════════════════════════════════════════════════════
#  CART
# ════════════════════════════════════════════════════════════════════════════

def cart_detail(request):
    cart = Cart(request)
    # Attach an update-form to each item
    for item in cart:
        item['form'] = CartAddForm(
            initial={'quantity': item['quantity'], 'override': True}
        )
    return render(request, 'cart.html', {'cart': cart})


@require_POST
def cart_add(request, product_id):
    cart    = Cart(request)
    product = get_object_or_404(Product, id=product_id, is_active=True)
    form    = CartAddForm(request.POST)
    if form.is_valid():
        cd = form.cleaned_data
        cart.add(product, quantity=cd['quantity'], override=cd['override'])
    # AJAX support
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'cart_count': len(cart)})
    return redirect('cart_detail')


@require_POST
def cart_remove(request, product_id):
    cart    = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.remove(product)
    return redirect('cart_detail')


@require_POST
def cart_update(request, product_id):
    cart    = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    form    = CartAddForm(request.POST)
    if form.is_valid():
        cd = form.cleaned_data
        cart.add(product, quantity=cd['quantity'], override=True)
    return redirect('cart_detail')


# ════════════════════════════════════════════════════════════════════════════
#  CHECKOUT & ORDERS
# ════════════════════════════════════════════════════════════════════════════

def checkout(request):
    cart = Cart(request)
    if len(cart) == 0:
        messages.warning(request, 'Your cart is empty.')
        return redirect('cart_detail')

    # Pre-fill form for logged-in users
    initial = {}
    if request.user.is_authenticated:
        u = request.user
        initial = {
            'first_name': u.first_name,
            'last_name':  u.last_name,
            'email':      u.email,
        }
        if hasattr(u, 'profile'):
            initial.update({
                'phone':   u.profile.phone,
                'address': u.profile.address,
                'city':    u.profile.city,
            })

    if request.method == 'POST':
        form = OrderCreateForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                order = form.save(commit=False)
                if request.user.is_authenticated:
                    order.user = request.user
                order.save()
                for item in cart:
                    OrderItem.objects.create(
                        order    = order,
                        product  = item['product'],
                        price    = item['price'],
                        quantity = item['quantity'],
                    )
                    # Decrement stock
                    p = item['product']
                    p.quantity = max(0, p.quantity - item['quantity'])
                    p.save()
                cart.clear()
            messages.success(request, f'Order #{order.id} placed successfully!')
            return redirect('order_confirm', order_id=order.id)
    else:
        form = OrderCreateForm(initial=initial)

    return render(request, 'checkout.html', {'cart': cart, 'form': form})


def order_confirm(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    # Allow anonymous users to see their own just-placed order
    if order.user and order.user != request.user:
        messages.error(request, 'Order not found.')
        return redirect('home')
    return render(request, 'order_confirm.html', {'order': order})


@login_required
def order_list(request):
    orders   = Order.objects.filter(user=request.user)
    paginator = Paginator(orders, settings.ORDERS_PER_PAGE)
    page_obj  = paginator.get_page(request.GET.get('page'))
    return render(request, 'order_list.html', {'page_obj': page_obj})


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'order_detail.html', {'order': order})


# ════════════════════════════════════════════════════════════════════════════
#  REVIEWS
# ════════════════════════════════════════════════════════════════════════════

@login_required
@require_POST
def add_review(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    if Review.objects.filter(product=product, user=request.user).exists():
        messages.warning(request, 'You have already reviewed this product.')
        return redirect(product.get_absolute_url())
    form = ReviewForm(request.POST)
    if form.is_valid():
        review = form.save(commit=False)
        review.product = product
        review.user    = request.user
        review.save()
        messages.success(request, 'Your review has been submitted!')
    else:
        messages.error(request, 'Please correct the form errors.')
    return redirect(product.get_absolute_url())


# ════════════════════════════════════════════════════════════════════════════
#  WISHLIST
# ════════════════════════════════════════════════════════════════════════════

@login_required
def wishlist(request):
    wl, _ = Wishlist.objects.get_or_create(user=request.user)
    return render(request, 'wishlist.html', {'wishlist': wl})


@login_required
def wishlist_toggle(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    wl, _   = Wishlist.objects.get_or_create(user=request.user)
    if wl.products.filter(id=product.id).exists():
        wl.products.remove(product)
        added = False
    else:
        wl.products.add(product)
        added = True
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'added': added})
    msg = 'Added to wishlist.' if added else 'Removed from wishlist.'
    messages.success(request, msg)
    return redirect(product.get_absolute_url())


# ════════════════════════════════════════════════════════════════════════════
#  ACCOUNTS
# ════════════════════════════════════════════════════════════════════════════

def register(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            UserProfile.objects.create(user=user)
            Wishlist.objects.create(user=user)
            login(request, user)
            messages.success(request, f'Welcome, {user.first_name}!')
            return redirect('home')
    else:
        form = RegisterForm()
    return render(request, 'register.html', {'form': form})


@login_required
def profile(request):
    orders = Order.objects.filter(user=request.user)[:5]
    profile_obj, _ = UserProfile.objects.get_or_create(user=request.user)
    return render(request, 'profile.html', {
        'orders':  orders,
        'profile': profile_obj,
    })


@login_required
def profile_edit(request):
    profile_obj, _ = UserProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        user_form    = UserEditForm(request.POST, instance=request.user)
        profile_form = ProfileEditForm(request.POST, request.FILES, instance=profile_obj)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('profile')
    else:
        user_form    = UserEditForm(instance=request.user)
        profile_form = ProfileEditForm(instance=profile_obj)
    return render(request, 'profile_edit.html', {
        'user_form':    user_form,
        'profile_form': profile_form,
    })



