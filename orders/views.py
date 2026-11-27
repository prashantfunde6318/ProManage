from django.db.models import Sum, F, Count
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from inventory.models import Product
from .models import Customer, Order
from .serializers import CustomerSerializer, OrderSerializer, CreateOrderSerializer
from .permissions import OrderPermission

class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.all().order_by("-created_at")
    serializer_class = CustomerSerializer
    permission_classes = [IsAuthenticated]
    search_fields = ["name", "email", "company"]
    ordering_fields = ["name", "created_at"]

class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.select_related("customer", "created_by").prefetch_related("items__product").all().order_by("-created_at")
    serializer_class = OrderSerializer
    permission_classes = [OrderPermission]
    filterset_fields = ["status", "customer"]
    search_fields = ["order_number", "customer__name", "customer__email"]
    ordering_fields = ["created_at", "updated_at"]

    def get_serializer_class(self):
        if self.action == "create":
            return CreateOrderSerializer
        return OrderSerializer

    @action(detail=True, methods=["post"])
    def update_status(self, request, pk=None):
        order = self.get_object()
        new_status = request.data.get("status")
        allowed = {
            "PENDING": ["CONFIRMED", "CANCELLED"],
            "CONFIRMED": ["SHIPPED", "CANCELLED"],
            "SHIPPED": ["DELIVERED"],
            "DELIVERED": [],
            "CANCELLED": [],
        }
        if new_status not in allowed.get(order.status, []):
            return Response({"detail": f"Cannot change {order.status} to {new_status}."}, status=400)
        if new_status == "CANCELLED":
            from django.db import transaction
            from inventory.models import StockMovement
            with transaction.atomic():
                for item in order.items.select_related("product"):
                    product = Product.objects.select_for_update().get(pk=item.product_id)
                    product.stock_quantity += item.quantity
                    product.save(update_fields=["stock_quantity", "updated_at"])
                    StockMovement.objects.create(
                        product=product, movement_type="IN", quantity=item.quantity,
                        note=f"Restock from cancelled order {order.order_number}", created_by=request.user
                    )
        order.status = new_status
        order.save(update_fields=["status", "updated_at"])
        return Response(OrderSerializer(order).data)

class DashboardView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        today = timezone.localdate()
        return Response({
            "total_products": Product.objects.filter(is_active=True).count(),
            "low_stock_products": Product.objects.filter(is_active=True, stock_quantity__lte=F("reorder_level")).count(),
            "total_customers": Customer.objects.count(),
            "total_orders": Order.objects.count(),
            "pending_orders": Order.objects.filter(status="PENDING").count(),
            "orders_today": Order.objects.filter(created_at__date=today).count(),
            "top_products_by_order_quantity": list(
                Product.objects.annotate(units_ordered=Sum("orderitem__quantity"))
                .values("id", "name", "sku", "units_ordered")
                .order_by("-units_ordered")[:5]
            ),
        })
