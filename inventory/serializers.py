from rest_framework import serializers
from .models import Category, Product, StockMovement

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = "__all__"

class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    is_low_stock = serializers.BooleanField(read_only=True)
    class Meta:
        model = Product
        fields = ["id", "sku", "name", "category", "category_name", "description",
                  "unit_price", "stock_quantity", "reorder_level", "is_low_stock",
                  "is_active", "created_at", "updated_at"]

class StockMovementSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source="created_by.username", read_only=True)
    class Meta:
        model = StockMovement
        fields = ["id", "product", "movement_type", "quantity", "note",
                  "created_by", "created_by_name", "created_at"]
        read_only_fields = ["created_by", "created_at"]
