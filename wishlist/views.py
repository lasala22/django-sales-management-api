from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions, status
from .models import Wishlist
from .serializers import WishlistSerializer
from products.models import Product

class WishlistView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        items = Wishlist.objects.filter(
            user=request.user
        ).select_related('product')
        return Response(WishlistSerializer(items, many=True).data)

    def post(self, request):
        product_id = request.data.get('product_id')
        product = Product.objects.filter(id=product_id, is_active=True).first()
        if not product:
            return Response({'error': 'Product not found.'}, status=404)
        item, created = Wishlist.objects.get_or_create(
            user=request.user,
            product=product
        )
        if not created:
            return Response(
                {'message': 'Product already in wishlist.'},
                status=200
            )
        return Response(WishlistSerializer(item).data, status=201)

class WishlistItemView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request, product_id):
        deleted, _ = Wishlist.objects.filter(
            user=request.user,
            product_id=product_id
        ).delete()
        if deleted:
            return Response({'message': 'Removed from wishlist.'})
        return Response({'error': 'Item not found in wishlist.'}, status=404)

class WishlistCheckView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, product_id):
        exists = Wishlist.objects.filter(
            user=request.user,
            product_id=product_id
        ).exists()
        return Response({'product_id': product_id, 'is_wishlisted': exists})
