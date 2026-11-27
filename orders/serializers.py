from django.db import transaction
from rest_framework import serializers
from inventory.models import Product, StockMovement
from .models import Customer, Order, OrderItem

class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = "__all__"

class OrderItemInputSerializer(serializers.Serializer):
    product = serializers.PrimaryKeyRelatedField(queryset=Product.objects.filter(is_active=True))
    quantity = serializers.IntegerField(min_value=1)

class OrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)
    sku = serializers.CharField(source="product.sku", read_only=True)
    class Meta:
        model = OrderItem
        fields = ["id", "product", "product_name", "sku", "quantity", "unit_price"]

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    total_amount = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)
    class Meta:
        model = Order
        fields = ["id", "order_number", "customer", "status", "notes", "items",
                  "total_amount", "created_by", "created_at", "updated_at"]
        read_only_fields = ["order_number", "status", "created_by", "created_at", "updated_at"]

class CreateOrderSerializer(serializers.Serializer):
    customer = serializers.PrimaryKeyRelatedField(queryset=Customer.objects.all())
    notes = serializers.CharField(required=False, allow_blank=True)
    items = OrderItemInputSerializer(many=True, allow_empty=False)

    def validate_items(self, items):
        product_ids = [item["product"].id for item in items]
        if len(product_ids) != len(set(product_ids)):
            raise serializers.ValidationError("A product can appear only once in an order.")
        return items

    @transaction.atomic
    def create(self, validated_data):
        items_data = validated_data.pop("items")
        order = Order.objects.create(
            customer=validated_data["customer"],
            notes=validated_data.get("notes", ""),
            created_by=self.context["request"].user,
            order_number=self._make_order_number()
        )
        for item in items_data:
            product = Product.objects.select_for_update().get(pk=item["product"].pk)
            qty = item["quantity"]
            if product.stock_quantity < qty:
                raise serializers.ValidationError(
                    {"stock": f"Insufficient stock for {product.name}. Available: {product.stock_quantity}"}
                )
            OrderItem.objects.create(order=order, product=product, quantity=qty, unit_price=product.unit_price)
            product.stock_quantity -= qty
            product.save(update_fields=["stock_quantity", "updated_at"])
            StockMovement.objects.create(
                product=product, movement_type="OUT", quantity=qty,
                note=f"Order {order.order_number}", created_by=self.context["request"].user
            )
        return order

    def _make_order_number(self):
        import uuid
        return "PM-" + uuid.uuid4().hex[:10].upper()
