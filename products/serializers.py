from rest_framework import serializers
from .models import Product, Invoice, InvoiceItem, StockMovement, StockMovementItem


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "price",
            "warehouse_quantity",
            "store_quantity",
            "product_code",
            "create_pro",
            "update_pro",
        ]
        read_only_fields = ["create_pro", "update_pro"]

class InvoiceItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)

    class Meta:
        model = InvoiceItem
        fields = [
            "id",
            "product",
            "product_name",
            "quantity",
            "price",
        ]


class InvoiceSerializer(serializers.ModelSerializer):
    items = InvoiceItemSerializer(many=True)
    totalPrice = serializers.DecimalField(
        max_digits=10, decimal_places=2, source="totalPrice", read_only=True
    )

    class Meta:
        model = Invoice
        fields = [
            "id",
            "invoice_number",
            "date",
            "create_at",
            "items",
            "totalPrice",
        ]
        read_only_fields = ["create_at"]

    def create(self, validated_data):
        items_data = validated_data.pop("items")
        invoice = Invoice.objects.create(**validated_data)
        for item_data in items_data:
            InvoiceItem.objects.create(invoice=invoice, **item_data)
        return invoice
    
class StockMovementItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)

    class Meta:
        model = StockMovementItem
        fields = [
            "id",
            "product",
            "product_name",
            "quantity",
        ]


class StockMovementSerializer(serializers.ModelSerializer):
    items = StockMovementItemSerializer(many=True)

    class Meta:
        model = StockMovement
        fields = [
            "id",
            "movement_types",
            "from_location",
            "to_location",
            "date",
            "items",
        ]

    def create(self, validated_data):
        items_data = validated_data.pop("items")
        movement = StockMovement.objects.create(**validated_data)
        for item_data in items_data:
            StockMovementItem.objects.create(movement=movement, **item_data)
        return movement 
