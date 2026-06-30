from rest_framework import serializers
from .models import Review

class ReviewSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    product_name = serializers.CharField(source='product.name', read_only=True)

    class Meta:
        model = Review
        fields = ['id', 'username', 'product', 'product_name',
                  'rating', 'comment', 'created_at']
        read_only_fields = ['created_at']

    def validate(self, attrs):
        user = self.context['request'].user
        product = attrs.get('product')
        if self.instance is None:
            if Review.objects.filter(user=user, product=product).exists():
                raise serializers.ValidationError('Bạn đã đánh giá sản phẩm này rồi.')
        return attrs

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)
