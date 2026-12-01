from django import forms
from django.utils.translation import gettext_lazy as _
from .models import Product, ProductImage

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name','name_te','category','description','description_te',
                  'price','mrp','stock','unit','min_order_qty','is_wholesale','wholesale_price',
                  'season_tag','is_active','featured','main_image']
        labels = {
            'name': _('Name (English)'),
            'name_te': _('Name (Telugu)'),
            'description': _('Description (English)'),
            'description_te': _('Description (Telugu)'),
        }
        widgets = {
            'description': forms.Textarea(attrs={'rows':4}),
            'description_te': forms.Textarea(attrs={'rows':4}),
        }

class ProductImageForm(forms.ModelForm):
    class Meta:
        model = ProductImage
        fields = ['image','alt']
        labels = {
            'alt': _('Image Alt Text'),
        }