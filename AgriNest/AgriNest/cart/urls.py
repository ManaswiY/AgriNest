from django.urls import path
from . import views

app_name = 'cart'

urlpatterns = [
    path('', views.product_list, name='product_list'),
    path('cart/', views.cart_detail, name='cart_detail'),
    path('cart/add/<int:product_id>/', views.cart_add, name='cart_add'),
    path('cart/remove/<int:product_id>/', views.cart_remove, name='cart_remove'),
    path('checkout/', views.checkout, name='checkout'),
    path('proceed-to-pay/', views.proceed_to_pay, name='proceed_to_pay'),
    path('seed/', views.seed_products, name='seed_products'),
    path('decrease/<int:product_id>/', views.cart_decrease, name='cart_decrease'),
]
