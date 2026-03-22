from django.urls import path

from django.contrib.auth import views as auth_views
from . import views


 
 

urlpatterns = [

    # ── Admin ────────────────────────────────────────────────────────────
   

    # ── Store ────────────────────────────────────────────────────────────
    path('',                                    views.home,                      name='home'),
    path('products/',                           views.product_list,              name='product_list'),
    path('products/category/<slug:slug>/',      views.product_list_by_category,  name='product_list_by_category'),
    path('products/<int:id>/<slug:slug>/',      views.product_detail,            name='product_detail'),
    path('products/<int:product_id>/review/',   views.add_review,                name='add_review'),

    # ── Cart ─────────────────────────────────────────────────────────────
    path('cart/',                               views.cart_detail,               name='cart_detail'),
    path('cart/add/<int:product_id>/',          views.cart_add,                  name='cart_add'),
    path('cart/remove/<int:product_id>/',       views.cart_remove,               name='cart_remove'),
    path('cart/update/<int:product_id>/',       views.cart_update,               name='cart_update'),

    # ── Checkout & Orders ─────────────────────────────────────────────────
    path('checkout/',                           views.checkout,                  name='checkout'),
    path('orders/',                             views.order_list,                name='order_list'),
    path('orders/<int:order_id>/',              views.order_detail,              name='order_detail'),
    path('orders/<int:order_id>/confirm/',      views.order_confirm,             name='order_confirm'),

    # ── Wishlist ──────────────────────────────────────────────────────────
    path('wishlist/',                           views.wishlist,                  name='wishlist'),
    path('wishlist/toggle/<int:product_id>/',   views.wishlist_toggle,           name='wishlist_toggle'),

    # ── Accounts ──────────────────────────────────────────────────────────
    path('register/',                           views.register,                  name='register'),
    path('profile/',                            views.profile,                   name='profile'),
    path('profile/edit/',                       views.profile_edit,              name='profile_edit'),

    # ── Auth (Django built-ins) ───────────────────────────────────────────
    path('login/',
         auth_views.LoginView.as_view(template_name='login.html'),
         name='login'),

    path('logout/',
         auth_views.LogoutView.as_view(),
         name='logout'),

    path('password-change/',
         auth_views.PasswordChangeView.as_view(
             template_name='password_change.html',
             success_url='/password-change/done/',
         ),
         name='password_change'),

    path('password-change/done/',
         auth_views.PasswordChangeDoneView.as_view(
             template_name='password_change_done.html',
         ),
         name='password_change_done'),

    path('password-reset/',
         auth_views.PasswordResetView.as_view(
             template_name='password_reset.html',
             email_template_name='/password_reset_email.html',
             success_url='/password-reset/done/',
         ),
         name='password_reset'),

    path('password-reset/done/',
         auth_views.PasswordResetDoneView.as_view(
             template_name='/password_reset_done.html',
         ),
         name='password_reset_done'),

    path('password-reset/<uidb64>/<token>/',
         auth_views.PasswordResetConfirmView.as_view(
             template_name='password_reset_confirm.html',
             success_url='/password-reset/complete/',
         ),
         name='password_reset_confirm'),

    path('password-reset/complete/',
         auth_views.PasswordResetCompleteView.as_view(
             template_name='password_reset_complete.html',
         ),
         name='password_reset_complete'),
]