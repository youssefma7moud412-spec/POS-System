from django.shortcuts import render
from rest_framework import viewsets,permissions
from .models import Product, Invoice, StockMovement
from .serializers import (
    ProductSerializer,
    InvoiceSerializer,
    StockMovementSerializer,

)

from products.permissions import IsAdminOrReadOnly

# Create your views here.



class ProductViewSet(viewsets.ModelViewSet):
    """
    CRUD كامل للـ Products
    """
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAuthenticated,IsAdminOrReadOnly]


class InvoiceViewSet(viewsets.ModelViewSet):
    """
    CRUD كامل للـ Invoices + nested items
    """
    queryset = Invoice.objects.all().prefetch_related("items__product")
    serializer_class = InvoiceSerializer
    permission_classes = [permissions.IsAuthenticated]


class StockMovementViewSet(viewsets.ModelViewSet):
    """
    CRUD كامل للـ StockMovements + nested items
    """
    queryset = StockMovement.objects.all().prefetch_related("items__product")
    serializer_class = StockMovementSerializer
    permission_classes = [permissions.IsAuthenticated]
