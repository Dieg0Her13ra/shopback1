from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import Cart, CartItem
from .serializers import CartSerializer, CartItemSerializer


class CartViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing shopping carts.
    Routes: /api/carts/{uuid}/
    """
    queryset = Cart.objects.prefetch_related(
        'items', 'items__variant', 'items__variant__product'
    ).all()
    serializer_class = CartSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['user']
    lookup_field = 'id'
    lookup_value_regex = '[0-9a-f-]+'

    def perform_create(self, serializer):
        """
        Automatically set the user when creating a cart.
        """
        # Set user to the authenticated user if they are logged in
        if self.request.user.is_authenticated:
            serializer.save(user=self.request.user)
        else:
            serializer.save()

    @action(detail=True, methods=['post'])
    def add_item(self, request, id=None):
        """
        Add or update an item in the cart.
        """
        cart = self.get_object()
        variant_id = request.data.get('variant_id')
        quantity = request.data.get('quantity', 1)

        if not variant_id:
            return Response(
                {'error': 'variant_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            variant_id=variant_id,
            defaults={'quantity': quantity}
        )

        if not created:
            cart_item.quantity += int(quantity)
            cart_item.save()

        serializer = CartItemSerializer(cart_item)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def remove_item(self, request, id=None):
        """
        Remove an item from the cart.
        """
        cart = self.get_object()
        item_id = request.data.get('item_id')

        try:
            cart_item = CartItem.objects.get(id=item_id, cart=cart)
            cart_item.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        except CartItem.DoesNotExist:
            return Response(
                {'error': 'Item not found'},
                status=status.HTTP_404_NOT_FOUND
            )


class CartItemViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing cart items.
    """
    queryset = CartItem.objects.select_related(
        'cart', 'variant', 'variant__product'
    ).all()
    serializer_class = CartItemSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['cart']
