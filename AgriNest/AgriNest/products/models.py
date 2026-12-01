from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator
from django.utils.text import slugify
from django.utils import timezone
from django.utils.translation import get_language
from decimal import Decimal
USER_MODEL = settings.AUTH_USER_MODEL
class Category(models.Model):
    name = models.CharField(max_length=255)
    slug = models.SlugField(null=True, blank=True)
    name_te = models.CharField(max_length=255, blank=True, null=True)
    image = models.ImageField(upload_to="category/", null=True, blank=True)
    class Meta:
        verbose_name_plural = "Categories"
        ordering = ['name']
    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name) or slugify(self.name_te) or "cat"
            slug = base_slug
            counter = 1
            while Category.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)
    def get_display_name(self):
        lang = get_language()
        return self.name_te if lang == 'te' and self.name_te else self.name
    def __str__(self):
        return self.get_display_name()
SEASON_CHOICES = (
    ("kharif", "Kharif"),
    ("rabi", "Rabi"),
    ("zaid", "Zaid"),
    ("all", "All season"),
)
class ProductManager(models.Manager):
    def active(self):
        return self.filter(is_active=True)
    def featured(self):
        return self.active().filter(featured=True)
    def by_season(self, season):
        return self.active().filter(season_tag=season)
class Product(models.Model):
    name = models.CharField(max_length=255)
    name_te = models.CharField(max_length=255, blank=True, verbose_name="Name (Telugu)")
    sku = models.CharField(max_length=100, null=False, default='DEFAULTSKU')    
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name="products")
    description = models.TextField(blank=True)
    description_te = models.TextField(blank=True, verbose_name="Description (Telugu)")
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.00'))])
    mrp = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    stock = models.PositiveIntegerField(default=0)
    unit = models.CharField(max_length=30, default="kg")
    main_image = models.ImageField(upload_to="products/main/", null=True, blank=True)
    min_order_qty = models.PositiveIntegerField(default=1)
    is_wholesale = models.BooleanField(default=False)
    wholesale_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    season_tag = models.CharField(max_length=20, choices=SEASON_CHOICES, null=True, blank=True, default='all')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)
    owner = models.ForeignKey(USER_MODEL, on_delete=models.CASCADE, null=True, blank=True)
    featured = models.BooleanField(default=False)
    objects = ProductManager()
    class Meta:
        ordering = ['-created_at']
    def save(self, *args, **kwargs):
        if not self.sku:
            import uuid
            prefix = slugify(self.name)[:8] or "prd"
            self.sku = f"{prefix}-{uuid.uuid4().hex[:4]}".upper()
        super().save(*args, **kwargs)
    def get_display_name(self):
        lang = get_language()
        return self.name_te if lang == 'te' and self.name_te else self.name
    def get_display_description(self):
        lang = get_language()
        return self.description_te if lang == 'te' and self.description_te else self.description
    def __str__(self):
        return self.get_display_name()
    def get_discount_percentage(self):
        if self.mrp and self.mrp > self.price:
            return int(((self.mrp - self.price) / self.mrp) * 100)
        return 0
    def has_stock(self, qty=1):
        return self.stock >= qty
    def get_effective_price(self, qty=1):
        if self.is_wholesale and self.wholesale_price and qty >= max(1, self.min_order_qty):
            return self.wholesale_price
        return self.price
class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="products/gallery/")
    alt = models.CharField(max_length=255, blank=True)
    def __str__(self):
        return f"Image for {self.product.get_display_name()}"