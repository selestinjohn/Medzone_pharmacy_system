from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()


# ---------------- Medicine List (Simple) ----------------
# This small helper model will let you keep track of existing medicine names
# so they appear in dropdowns automatically.
class MedicineName(models.Model):
    name = models.CharField(max_length=255, unique=True)

    def __str__(self):
        return self.name


# ---------------- Sale Model ----------------
class Sale(models.Model):
    medicine_name = models.ForeignKey(MedicineName, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    buying_price = models.DecimalField(max_digits=12, decimal_places=2)
    selling_price = models.DecimalField(max_digits=12, decimal_places=2)
    total = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    profit = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    cashier = models.ForeignKey(User, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        # Calculate total and profit each time a sale is saved
        self.total = self.quantity * self.selling_price
        self.profit = (self.selling_price - self.buying_price) * self.quantity
        super().save(*args, **kwargs)

        # Automatically reduce stock
        StockAdjustment.objects.create(
            medicine_name=self.medicine_name,
            change=-self.quantity,
            reason="Sale deduction",
            admin=self.cashier
        )

    def __str__(self):
        return f"{self.medicine_name.name} - {self.quantity} sold"


# ---------------- Stock Adjustment Model ----------------
class StockAdjustment(models.Model):
    medicine_name = models.ForeignKey(MedicineName, on_delete=models.CASCADE)
    change = models.IntegerField()
    reason = models.CharField(max_length=255)
    admin = models.ForeignKey(User, on_delete=models.PROTECT)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.medicine_name.name} ({self.change})"


# ---------------- Audit Log Model ----------------
class AuditLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=200)
    created_at = models.DateTimeField(default=timezone.now)
    meta = models.JSONField(blank=True, null=True)

    def __str__(self):
        return f"{self.created_at} - {self.user} - {self.action}"
