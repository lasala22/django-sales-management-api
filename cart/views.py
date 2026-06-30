from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions, status
from .models import Cart, CartItem
from .serializers import CartSerializer, AddToCartSerializer
from products.models import Product
# Create your views here.

class CartView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_cart(self):
        cart, _ = Cart.objects.get_or_create(user=self.request.user)
        return cart

    def get(self, request):
        cart = self.get_cart()
        return Response(CartSerializer(cart).data)

    def post(self, request):
        serializer = AddToCartSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)
        product = Product.objects.filter(
            id=serializer.validated_data['product_id'], is_active=True).first()
        if not product:
            return Response({'error': 'Sản phẩm không tồn tại.'}, status=404)
        qty = serializer.validated_data['quantity']
        cart = self.get_cart()
        item, created = CartItem.objects.get_or_create(cart=cart, product=product)
        if not created:
            item.quantity += qty
        else:
            item.quantity = qty
        item.save()
        return Response(CartSerializer(cart).data, status=201 if created else 200)

    def delete(self, request):
        cart = self.get_cart()
        cart.items.all().delete()
        return Response({'message': 'Đã xóa toàn bộ giỏ hàng.'})

class CartItemView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def patch(self, request, item_id):
        try:
            item = CartItem.objects.get(id=item_id, cart__user=request.user)
        except CartItem.DoesNotExist:
            return Response({'error': 'Không tìm thấy sản phẩm.'}, status=404)
        qty = request.data.get('quantity')
        if qty and int(qty) > 0:
            item.quantity = int(qty)
            item.save()
        return Response(CartSerializer(item.cart).data)

    def delete(self, request, item_id):
        try:
            item = CartItem.objects.get(id=item_id, cart__user=request.user)
        except CartItem.DoesNotExist:
            return Response({'error': 'Không tìm thấy sản phẩm.'}, status=404)
        cart = item.cart
        item.delete()
        return Response(CartSerializer(cart).data)