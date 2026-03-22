"""
badhu/admin.py  — Admin configuration for all models.
Extended from your original admin.py.
"""

from django.contrib import admin
from django.utils.html import format_html

from .models import Post, Category, Product, Review, Order, OrderItem, Wishlist, UserProfile


# ── Helpers ───────────────────────────────────────────────────────────────────
def image_tag(obj):
    if obj.image:
        return format_html('<img src="{}" width="50" height="50" style="object-fit:cover;border-radius:4px" />', obj.image.url)
    return '—'
image_tag.short_description = 'Preview'


# ── Post ──────────────────────────────────────────────────────────────────────
@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display  = ('id', 'title')
    search_fields = ('title',)


# ── Category ──────────────────────────────────────────────────────────────────
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display        = ('id', 'name', 'slug', 'quality', 'quantity', 'is_active', image_tag, 'created_at')
    list_editable       = ('is_active',)
    search_fields       = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}
    list_filter         = ('is_active', 'created_at', 'quality')


# ── Product ───────────────────────────────────────────────────────────────────
class ReviewInline(admin.TabularInline):
    model  = Review
    extra  = 0
    readonly_fields = ('user', 'rating', 'title', 'body', 'created_at')


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display        = ('id', 'name', 'category', 'price', 'discount_price',
                           'quantity', 'is_active', 'is_featured', image_tag, 'created_at')
    list_editable       = ('price', 'discount_price', 'quantity', 'is_active', 'is_featured')
    search_fields       = ('name', 'slug', 'description')
    prepopulated_fields = {'slug': ('name',)}
    list_filter         = ('is_active', 'is_featured', 'category', 'created_at')
    inlines             = [ReviewInline]
    fieldsets = (
        ('Basic',    {'fields': ('category', 'post', 'name', 'slug', 'description')}),
        ('Pricing',  {'fields': ('price', 'discount_price')}),
        ('Stock',    {'fields': ('quantity', 'quality')}),
        ('Media',    {'fields': ('image',)}),
        ('Flags',    {'fields': ('is_active', 'is_featured')}),
    )


# ── Review ────────────────────────────────────────────────────────────────────
@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display  = ('id', 'product', 'user', 'rating', 'title', 'created_at')
    list_filter   = ('rating',)
    search_fields = ('product__name', 'user__username', 'title')
    readonly_fields = ('product', 'user', 'created_at')


# ── Order ─────────────────────────────────────────────────────────────────────
class OrderItemInline(admin.TabularInline):
    model  = OrderItem
    extra  = 0
    readonly_fields = ('product', 'price', 'quantity')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display   = ('id', 'user', 'first_name', 'last_name', 'email',
                      'status', 'paid', 'created_at')
    list_editable  = ('status', 'paid')
    list_filter    = ('status', 'paid', 'created_at')
    search_fields  = ('first_name', 'last_name', 'email', 'payment_id')
    readonly_fields = ('created_at', 'updated_at')
    inlines        = [OrderItemInline]


# ── Wishlist ──────────────────────────────────────────────────────────────────
@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display  = ('user', 'updated_at')
    search_fields = ('user__username',)
    filter_horizontal = ('products',)


# ── UserProfile ───────────────────────────────────────────────────────────────
@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display  = ('user', 'phone', 'city', 'created_at')
    search_fields = ('user__username', 'phone', 'city')

