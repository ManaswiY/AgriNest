from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('checkout/', views.checkout, name='checkout'),
    path('simulate-payment/', views.simulate_payment, name='simulate_payment'),
    path('my-orders/', views.order_list, name='order_list'),
    path('order/<int:pk>/', views.order_detail, name='order_detail'),
    path('payments/', views.payment_history, name='payment_history'),  # NEW

]
