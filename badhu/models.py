from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils.text import slugify


# ── Post (your original model, kept as-is) ──────────────────────────────────
class Post(models.Model):
    title = models.CharField(max_length=200)

    class Meta:
        ordering = ['title']

    def __str__(self):
        return self.title


# ── Category (extended from your original) ───────────────────────────────────
class Category(models.Model):
    post        = models.ForeignKey(Post, on_delete=models.CASCADE,
                                    related_name='categories', null=True, blank=True)
    name        = models.CharField(max_length=100)
    slug        = models.SlugField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    image       = models.ImageField(upload_to='category_images/', blank=True, null=True)
    quality     = models.CharField(max_length=100, blank=True)
    quantity    = models.IntegerField(default=0)
    parent      = models.ForeignKey('self', blank=True, null=True,
                                    related_name='subcategories', on_delete=models.CASCADE)
    is_active   = models.BooleanField(default=True)
    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('product_list_by_category', args=[self.slug])


# ── Product (extended from your original with price, stock, discount) ────────
class Product(models.Model):
    post           = models.ForeignKey(Post, on_delete=models.CASCADE,
                                       related_name='products', null=True, blank=True)
    category       = models.ForeignKey(Category, on_delete=models.CASCADE,
                                       related_name='products', null=True, blank=True)
    name           = models.CharField(max_length=100)
    slug           = models.SlugField(max_length=100, unique=True)
    description    = models.TextField(blank=True)
    image          = models.ImageField(upload_to='product_images/', blank=True, null=True)
    quality        = models.CharField(max_length=100, blank=True)
    quantity       = models.IntegerField(default=0)   # stock
    price          = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    discount_price = models.DecimalField(max_digits=10, decimal_places=2,
                                         null=True, blank=True)
    is_active      = models.BooleanField(default=True)
    is_featured    = models.BooleanField(default=False)
    created_at     = models.DateTimeField(auto_now_add=True)
    updated_at     = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('product_detail', args=[self.id, self.slug])

    # ── Computed helpers ──────────────────────────────────────────────────
    @property
    def effective_price(self):
        return self.discount_price if self.discount_price else self.price

    @property
    def discount_percent(self):
        if self.discount_price and self.price:
            return round((1 - self.discount_price / self.price) * 100)
        return 0

    @property
    def in_stock(self):
        return self.quantity > 0

    @property
    def average_rating(self):
        qs = self.reviews.all()
        return round(sum(r.rating for r in qs) / qs.count(), 1) if qs.exists() else 0


# ── Review ────────────────────────────────────────────────────────────────────
class Review(models.Model):
    RATING = [(i, f'{i} Star{"s" if i > 1 else ""}') for i in range(1, 6)]

    product    = models.ForeignKey(Product, related_name='reviews', on_delete=models.CASCADE)
    user       = models.ForeignKey(User, related_name='reviews', on_delete=models.CASCADE)
    rating     = models.PositiveSmallIntegerField(choices=RATING)
    title      = models.CharField(max_length=200)
    body       = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('product', 'user')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username} → {self.product.name} ({self.rating}★)'


# ── Wishlist ──────────────────────────────────────────────────────────────────
class Wishlist(models.Model):
    user       = models.OneToOneField(User, related_name='wishlist', on_delete=models.CASCADE)
    products   = models.ManyToManyField(Product, related_name='wishlisted_by', blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.user.username}\'s wishlist'


# ── Order ─────────────────────────────────────────────────────────────────────
class Order(models.Model):
    STATUS = [
        ('pending',    'Pending'),
        ('confirmed',  'Confirmed'),
        ('processing', 'Processing'),
        ('shipped',    'Shipped'),
        ('delivered',  'Delivered'),
        ('cancelled',  'Cancelled'),
    ]

    user        = models.ForeignKey(User, related_name='orders',
                                    on_delete=models.SET_NULL, null=True, blank=True)
    first_name  = models.CharField(max_length=100)
    last_name   = models.CharField(max_length=100)
    email       = models.EmailField()
    phone       = models.CharField(max_length=20)
    address     = models.CharField(max_length=250)
    city        = models.CharField(max_length=100)
    state       = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    country     = models.CharField(max_length=100, default='Nepal')
    status      = models.CharField(max_length=20, choices=STATUS, default='pending')
    paid        = models.BooleanField(default=False)
    payment_id  = models.CharField(max_length=250, blank=True)
    note        = models.TextField(blank=True)
    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Order #{self.id} — {self.first_name} {self.last_name}'

    def get_total_cost(self):
        return sum(item.get_cost() for item in self.items.all())

    def get_item_count(self):
        return sum(item.quantity for item in self.items.all())


# ── OrderItem ─────────────────────────────────────────────────────────────────
class OrderItem(models.Model):
    order    = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    product  = models.ForeignKey(Product, related_name='order_items',
                                 on_delete=models.SET_NULL, null=True)
    price    = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        name = self.product.name if self.product else 'Deleted Product'
        return f'{self.quantity}× {name}'

    def get_cost(self):
        return self.price * self.quantity


# ── UserProfile (extends Django User) ────────────────────────────────────────
class UserProfile(models.Model):
    user       = models.OneToOneField(User, related_name='profile', on_delete=models.CASCADE)
    phone      = models.CharField(max_length=20, blank=True)
    address    = models.TextField(blank=True)
    city       = models.CharField(max_length=100, blank=True)
    avatar     = models.ImageField(upload_to='avatars/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.user.username} profile'