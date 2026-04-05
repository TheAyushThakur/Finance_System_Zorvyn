from rest_framework import generics, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import Category
from .serializers import CategorySerializer, CategoryWriteSerializer
from core.permissions import IsOwnerOrAdmin


class CategoryListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsOwnerOrAdmin]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category_type']
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'created_at']

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return Category.objects.all()
        return Category.objects.filter(user=user)

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return CategoryWriteSerializer
        return CategorySerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class CategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsOwnerOrAdmin]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return Category.objects.all()
        return Category.objects.filter(user=user)

    def get_serializer_class(self):
        if self.request.method in ('PUT', 'PATCH'):
            return CategoryWriteSerializer
        return CategorySerializer