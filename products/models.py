from django.db import models
from django.utils import timezone
from decimal import Decimal
from django.core.exceptions import ValidationError


class Product(models.Model):
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    warehouse_quantity = models.PositiveIntegerField()
    store_quantity = models.PositiveIntegerField()
    product_code = models.CharField(max_length=10, unique=True, null=True, blank=True)
    create_pro = models.DateTimeField(auto_now_add=True)
    update_pro = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def save(self, *args, **kwargs):
        # لو لم يُحدد product_code نولده تلقائيًا
        if not self.product_code:
            last_product = Product.objects.order_by("-id").first()
            if last_product and last_product.product_code:
                try:
                    last_num = int(last_product.product_code[1:])
                except Exception:
                    last_num = 0
                self.product_code = f"P{last_num+1:05d}"
            else:
                self.product_code = "P00001"
        else:
            # نمنع تغيّر product_code بعد إنشائه
            if self.pk:
                orig = Product.objects.filter(pk=self.pk).first()
                if orig and orig.product_code and orig.product_code != self.product_code:
                    raise ValueError("product_code cannot be changed once set.")
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} {self.product_code}"


class Invoice(models.Model):
    invoice_number = models.CharField(unique=True, blank=True, max_length=20)
    date = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.invoice_number:  # أول مرة بس
            last_invoice = Invoice.objects.order_by("-id").first()
            if last_invoice and last_invoice.invoice_number:
                try:
                    last_num = int(last_invoice.invoice_number[3:])  # بعد "INV"
                except Exception:
                    last_num = 0
                self.invoice_number = f"INV{last_num+1:05d}"
            else:
                self.invoice_number = "INV00001"
        super().save(*args, **kwargs)

    @property
    def totalPrice(self):
        return sum(item.subtotal for item in self.items.all())

    def __str__(self):
        return f"Invoice {self.invoice_number} {self.date.date()}"

    # def totalPrice(self):
    #     """حساب إجمالي الفاتورة (يعيد Decimal)."""
    #     total = Decimal("0.00")
    #     for item in self.items.all():
    #         total += (item.price * item.quantity)
    #     return total
    

class InvoiceItem(models.Model):
    invoice =models.ForeignKey(Invoice ,related_name="items",on_delete=models.CASCADE)
    product =models.ForeignKey(Product,related_name="items" ,on_delete=models.PROTECT)
    quantity =models.PositiveIntegerField()
    price =models.DecimalField(max_digits=10, decimal_places=2)

    @property
    def subtotal(self):
        return self.quantity * self.price

    def __str__(self):
     return f"{self.product.name} x {self.quantity} @ {self.price}"

class StockMovement(models.Model):
   
    MOVEMENT_TYPES=[
        ("sale","Sale"),
        ("restock","Restock"),
        ("transfer","Transfer"),
    ]

    LOCATION_CHOICE=[
        ("warehouse","Warehouse"),
        ("store","Store"),
        ("external","External"),
    ]
    
    movement_type=models.CharField(max_length=10, choices=MOVEMENT_TYPES)
    from_location=models.CharField(max_length=10,choices=LOCATION_CHOICE)
    to_location =models.CharField(max_length=20, choices=LOCATION_CHOICE)
    date=models.DateTimeField(default=timezone.now) 


    def __str__(self):
        return f"{self.get_movement_type_display()} @ {self.date.date()}"



class StockMovementItem(models.Model):
    """
    يربط بين StockMovement و Product ويحدد الكمية المتأثرة.
    (مثلاً عند sale: from_location=store و to_location=external)
    """
    movement = models.ForeignKey(StockMovement, related_name="items", on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.product.name} x {self.quantity} ({self.movement})"



