from django.contrib import admin
from .models import Coupon
# Register your models here.

@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ['code', 'discount_type', 'discount_value',
                    'used_count', 'max_uses', 'is_active', 'end_date']
    list_filter = ['discount_type', 'is_active']
    search_fields = ['code', 'description']
