from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions
from django.db.models import Sum, Count, Avg
from django.db.models.functions import TruncMonth
from django.utils import timezone
from orders.models import Order, OrderItem
from products.models import Product
from users.models import User
from reviews.models import Review

class IsAdminUser(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_staff

class OverviewView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        today = timezone.now().date()
        month_start = today.replace(day=1)
        total_revenue = Order.objects.filter(
            status='delivered').aggregate(total=Sum('total_price'))['total'] or 0
        month_revenue = Order.objects.filter(
            status='delivered',
            created_at__date__gte=month_start
        ).aggregate(total=Sum('total_price'))['total'] or 0
        return Response({
            'total_users': User.objects.count(),
            'total_products': Product.objects.filter(is_active=True).count(),
            'total_orders': Order.objects.count(),
            'pending_orders': Order.objects.filter(status='pending').count(),
            'total_revenue': total_revenue,
            'month_revenue': month_revenue,
            'total_reviews': Review.objects.count(),
            'average_rating': Review.objects.aggregate(avg=Avg('rating'))['avg'],
        })

class RevenueByMonthView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        data = (Order.objects
                .filter(status='delivered')
                .annotate(month=TruncMonth('created_at'))
                .values('month')
                .annotate(revenue=Sum('total_price'), order_count=Count('id'))
                .order_by('month'))
        return Response([{
            'month': item['month'].strftime('%Y-%m'),
            'revenue': item['revenue'],
            'order_count': item['order_count'],
        } for item in data])

class TopProductsView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        top = (OrderItem.objects
               .values('product__id', 'product__name', 'product__price')
               .annotate(total_sold=Sum('quantity'), total_revenue=Sum('unit_price'))
               .order_by('-total_sold')[:10])
        return Response(list(top))

class OrderStatusSummaryView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        data = (Order.objects
                .values('status')
                .annotate(count=Count('id'))
                .order_by('status'))
        status_map = dict(Order.STATUS_CHOICES)
        return Response([{
            'status': item['status'],
            'label': status_map.get(item['status'], item['status']),
            'count': item['count'],
        } for item in data])

class RecentOrdersView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        from orders.serializers import OrderSerializer
        orders = Order.objects.select_related('user').order_by('-created_at')[:10]
        return Response(OrderSerializer(orders, many=True).data)
