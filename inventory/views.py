from django.db import transaction
from django.db.models import F
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Category, Product, StockMovement
from .serializers import CategorySerializer, ProductSerializer, StockMovementSerializer
from .permissions import IsManagerOrReadOnly

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all().order_by("name")
    serializer_class = CategorySerializer
    permission_classes = [IsManagerOrReadOnly]
    search_fields = ["name"]
    ordering_fields = ["name", "created_at"]

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.select_related("category").all().order_by("-created_at")
    serializer_class = ProductSerializer
    permission_classes = [IsManagerOrReadOnly]
    filterset_fields = ["category", "is_active"]
    search_fields = ["sku", "name", "description", "category__name"]
    ordering_fields = ["name", "unit_price", "stock_quantity", "created_at"]

    @action(detail=False, methods=["get"])
    def low_stock(self, request):
        products = self.get_queryset().filter(stock_quantity__lte=F("reorder_level"))
        page = self.paginate_queryset(products)
        serializer = self.get_serializer(page if page is not None else products, many=True)
        return self.get_paginated_response(serializer.data) if page is not None else Response(serializer.data)

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def adjust_stock(self, request, pk=None):
        product = self.get_object()
        movement_type = request.data.get("movement_type")
        try:
            quantity = int(request.data.get("quantity", 0))
        except (TypeError, ValueError):
            return Response({"detail": "quantity must be a positive integer."}, status=400)
        if quantity <= 0 or movement_type not in ("IN", "OUT"):
            return Response({"detail": "Use movement_type IN or OUT and a positive quantity."}, status=400)
        if movement_type == "OUT" and quantity > product.stock_quantity:
            return Response({"detail": "Insufficient stock."}, status=400)
        with transaction.atomic():
            locked = Product.objects.select_for_update().get(pk=product.pk)
            if movement_type == "OUT" and quantity > locked.stock_quantity:
                return Response({"detail": "Insufficient stock."}, status=400)
            if movement_type == "IN":
                locked.stock_quantity = F("stock_quantity") + quantity
            else:
                locked.stock_quantity = F("stock_quantity") - quantity
            locked.save(update_fields=["stock_quantity", "updated_at"])
            locked.refresh_from_db()
            movement = StockMovement.objects.create(
                product=locked, movement_type=movement_type, quantity=quantity,
                note=request.data.get("note", ""), created_by=request.user
            )
        return Response({"product": ProductSerializer(locked).data,
                         "movement": StockMovementSerializer(movement).data}, status=status.HTTP_200_OK)
