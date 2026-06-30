from rest_framework import serializers
from .models import Order, OrderItem
from products.models import Product
from coupons.models import Coupon

class OrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    subtotal = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = ['id', 'product', 'product_name', 'quantity', 'unit_price', 'subtotal']
        read_only_fields = ['unit_price']

    def get_subtotal(self, obj):
        return obj.get_subtotal()

class OrderItemCreateSerializer(serializers.Serializer):
    product_id = serializers.IntegerField()
    quantity = serializers.IntegerField(min_value=1)

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    username = serializers.CharField(source='user.username', read_only=True)
    order_items = OrderItemCreateSerializer(many=True, write_only=True)
    coupon_code = serializers.CharField(write_only=True, required=False, allow_blank=True)
    coupon_info = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = [
            'id', 'username', 'status',
            'original_price', 'discount_amount', 'total_price',
            'coupon_code', 'coupon_info',
            'shipping_address', 'payment_method', 'note',
            'items', 'order_items', 'created_at'
        ]
        read_only_fields = [
            'original_price', 'discount_amount',
            'total_price', 'created_at', 'status'
        ]

    def get_coupon_info(self, obj):
        if obj.coupon:
            return {
                'code': obj.coupon.code,
                'discount_type': obj.coupon.discount_type,
                'discount_value': str(obj.coupon.discount_value),
            }
        return None

    def create(self, validated_data):
        order_items_data = validated_data.pop('order_items')
        coupon_code = validated_data.pop('coupon_code', None)

        # Tính tổng tiền gốc
        order = Order.objects.create(**validated_data)
        original_total = 0

        for item_data in order_items_data:
            product = Product.objects.get(id=item_data['product_id'])
            qty = item_data['quantity']

            if product.stock < qty:
                order.delete()
                raise serializers.ValidationError(
                    f'Product "{product.name}" is out of stock.')

            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=qty,
                unit_price=product.price
            )
            product.stock -= qty
            product.save()
            original_total += qty * product.price

        # Xử lý coupon
        discount = 0
        if coupon_code:
            try:
                coupon = Coupon.objects.get(code=coupon_code.upper())
                if not coupon.is_valid():
                    raise serializers.ValidationError(
                        'Coupon is expired or no longer valid.')
                if original_total < coupon.min_order_value:
                    raise serializers.ValidationError(
                        f'Minimum order value is {coupon.min_order_value:,.0f} '
                        f'to use this coupon.')

                discount = coupon.calculate_discount(original_total)

                # Tăng used_count khi đặt hàng thành công
                coupon.used_count += 1
                coupon.save()

                order.coupon = coupon
            except Coupon.DoesNotExist:
                raise serializers.ValidationError('Coupon not found.')

        order.original_price = original_total
        order.discount_amount = discount
        order.total_price = original_total - discount
        order.save()
        return order