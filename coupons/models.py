from django.db import models
from django.utils import timezone
# Create your models here.

class Coupon(models.Model):
    TYPE_CHOICES = [
        ('percent', 'Percentage'),
        ('fixed', 'Fixed Amount'),
    ]
    code = models.CharField(max_length=20, unique=True)
    description = models.CharField(max_length=200, blank=True)
    discount_type = models.CharField(max_length=10, choices=TYPE_CHOICES, default='percent')
    discount_value = models.DecimalField(max_digits=10, decimal_places=0)
    min_order_value = models.DecimalField(max_digits=12, decimal_places=0, default=0)
    max_uses = models.PositiveIntegerField(default=100)
    used_count = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    start_date = models.DateTimeField(default=timezone.now)
    end_date = models.DateTimeField()

    class Meta:
        verbose_name = 'Coupon'
        verbose_name_plural = 'Coupons'

    def is_valid(self):
        now = timezone.now()
        return (
            self.is_active and
            self.used_count < self.max_uses and
            self.start_date <= now <= self.end_date
        )

    def calculate_discount(self, order_total):
        if not self.is_valid() or order_total < self.min_order_value:
            return 0
        if self.discount_type == 'percent':
            return round(order_total * self.discount_value / 100)
        return min(self.discount_value, order_total)

    def __str__(self):
        return self.code
