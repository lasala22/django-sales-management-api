from rest_framework import serializers
from .models import Coupon

class CouponSerializer(serializers.ModelSerializer):
    is_valid = serializers.SerializerMethodField()

    class Meta:
        model = Coupon
        fields = ['id', 'code', 'description', 'discount_type', 'discount_value',
                  'min_order_value', 'max_uses', 'used_count', 'is_active',
                  'start_date', 'end_date', 'is_valid']
        read_only_fields = ['used_count']

    def get_is_valid(self, obj):
        return obj.is_valid()

class ApplyCouponSerializer(serializers.Serializer):
    code = serializers.CharField()
    order_total = serializers.DecimalField(max_digits=14, decimal_places=0)
