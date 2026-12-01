from django.urls import path
from . import views

app_name = 'products'

urlpatterns = [
    path('', views.home, name='home'),
    path('list/', views.product_list, name='product_list'),
    path('product/<int:pk>/', views.product_detail, name='product_detail'),
    path('add/', views.add_to_cart, name='add_product'),
    # cart
    path('cart/', views.view_cart, name='view_cart'),
    path('cart/add/', views.cart_add_ajax, name='cart_add_ajax'),
    path('cart/update/', views.cart_update_ajax, name='cart_update_ajax'),
    path('cart/remove/', views.cart_remove_ajax, name='cart_remove_ajax'),
]