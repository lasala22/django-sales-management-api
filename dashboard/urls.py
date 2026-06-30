from django.urls import path
from . import views

urlpatterns = [
    path('overview/', views.OverviewView.as_view(), name='dashboard_overview'),
    path('revenue/', views.RevenueByMonthView.as_view(), name='revenue_by_month'),
    path('top-products/', views.TopProductsView.as_view(), name='top_products'),
    path('order-status/', views.OrderStatusSummaryView.as_view(), name='order_status'),
    path('recent-orders/', views.RecentOrdersView.as_view(), name='recent_orders'),
]
