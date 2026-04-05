from rest_framework import generics, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import Transaction
from .serializers import TransactionSerializer, TransactionWriteSerializer
from .filters import TransactionFilter
from core.permissions import IsOwnerOrAdmin


class TransactionListCreateView(generics.ListCreateAPIView):
    """ GET, POST """
    permission_classes = [IsOwnerOrAdmin]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = TransactionFilter
    search_fields = ['description', 'notes']
    ordering_fields = ['date', 'amount', 'created_at']
    ordering = ['-date']

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return Transaction.objects.all().select_related('category', 'user')
        return Transaction.objects.filter(user=user).select_related('category', 'user')
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return TransactionWriteSerializer
        return TransactionSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class TransactionDetailView(generics.RetrieveUpdateDestroyAPIView):
    """ GET, PUT, PATCH, DELETE """
    permission_classes = [IsOwnerOrAdmin]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return Transaction.objects.all().select_related('category', 'user')
        return Transaction.objects.filter(user=user).select_related('category', 'user')
    
    def get_serializer_class(self):
        if self.request.method in ('PUT', 'PATCH'):
            return TransactionWriteSerializer
        return TransactionSerializer