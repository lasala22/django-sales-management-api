from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Coupon
from .serializers import CouponSerializer, ApplyCouponSerializer
# Create your views here.

class CouponViewSet(viewsets.ModelViewSet):
    queryset = Coupon.objects.all()
    serializer_class = CouponSerializer

    def get_permissions(self):
        if self.action in ['list', 'retrieve', 'apply']:
            return [permissions.IsAuthenticated()]
        return [permissions.IsAdminUser()]

    @action(detail=False, methods=['post'])
    def apply(self, request):
        serializer = ApplyCouponSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        code = serializer.validated_data['code']
        order_total = serializer.validated_data['order_total']

        try:
            coupon = Coupon.objects.get(code=code.upper())
        except Coupon.DoesNotExist:
            return Response({'error': 'Coupon not found.'}, status=404)

        if not coupon.is_valid():
            return Response({'error': 'Coupon is expired or no longer valid.'}, status=400)

        if order_total < coupon.min_order_value:
            return Response({
                'error': f'Minimum order value is {coupon.min_order_value:,.0f} to use this coupon.'
            }, status=400)

        discount = coupon.calculate_discount(order_total)
        return Response({
            'code': coupon.code,
            'discount_type': coupon.discount_type,
            'discount_value': coupon.discount_value,
            'discount_amount': discount,
            'final_total': order_total - discount,
        })
