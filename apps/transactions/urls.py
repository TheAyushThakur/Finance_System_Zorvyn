from django.urls import path
from . import views

urlpatterns = [
    path('', views.TransactionListCreateView.as_view(), name='transaction_list_create'),
    path('<int:pk>/', views.TransactionDetailView.as_view(), name='transaction_detail'),
]