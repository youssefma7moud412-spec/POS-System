from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import ProductViewSet, InvoiceViewSet, StockMovementViewSet

router = DefaultRouter()
router.register(r'products', ProductViewSet, basename='product')
router.register(r'invoices', InvoiceViewSet, basename='invoice')
router.register(r'movements', StockMovementViewSet, basename='movement')

urlpatterns = router.urls
