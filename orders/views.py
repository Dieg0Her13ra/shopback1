from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import Order, OrderItem
from .serializers import OrderSerializer, OrderItemSerializer

from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import status

from shopping.models import Cart
from shipping.models import Direccion
from payments.models import PaymentProcessor, Payment
from payments.stripe_service import StripeService
from django.conf import settings


class OrderViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing orders.
    Routes: /api/orders/{uuid}/
    """
    queryset = Order.objects.select_related(
        'user').prefetch_related('items').all()
    serializer_class = OrderSerializer
    filter_backends = [DjangoFilterBackend,
                       filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['user', 'status']
    search_fields = ['order_number', 'contact_email', 'tracking_number']
    ordering_fields = ['created_at', 'grand_total']
    ordering = ['-created_at']
    lookup_field = 'order_number'
    lookup_value_regex = '[0-9a-f-]+'

    def get_object(self):
        """
        Override to allow lookup by order_number (UUID) instead of pk (ID).
        This allows URLs like /api/orders/{order_number}/create-payment-intent/
        """
        lookup_url_kwarg = self.lookup_url_kwarg or self.lookup_field
        lookup_value = self.kwargs[lookup_url_kwarg]

        # Try UUID lookup first (for order_number field)
        try:
            import uuid
            uuid_value = uuid.UUID(lookup_value)
            obj = self.get_queryset().get(order_number=uuid_value)
        except (ValueError, TypeError, Order.DoesNotExist):
            # Fall back to ID lookup (for backward compatibility)
            try:
                obj = self.get_queryset().get(pk=int(lookup_value))
            except (ValueError, Order.DoesNotExist):
                from django.http import Http404
                raise Http404("Order not found")

        # Check permissions
        self.check_object_permissions(self.request, obj)
        return obj

    @action(detail=False, methods=['post'])
    def create_from_cart(self, request):
        """
        Create an order from a shopping cart.

        Expected payload:
        {
            "cart_id": 1,
            "shipping_address_id": 2,
            "user": 1,  # optional, can be inferred from request.user
            "items_total": "500.00",
            "shipping_cost": "99.00",
            "grand_total": "599.00"
        }
        """
        cart_id = request.data.get('cart_id')
        shipping_address_id = request.data.get('shipping_address_id')

        if not cart_id or not shipping_address_id:
            return Response(
                {'error': 'cart_id and shipping_address_id are required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            # Get cart and validate
            cart = Cart.objects.get(id=cart_id, user=request.user)
            if not cart.items.exists():
                return Response(
                    {'error': 'Cart is empty'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Get shipping address
            direccion = Direccion.objects.get(
                id=shipping_address_id, user=request.user)

            # Create order
            order = Order.objects.create(
                user=request.user,
                status=Order.OrderStatus.PENDING,
                items_total=request.data.get('items_total'),
                shipping_cost=request.data.get('shipping_cost'),
                grand_total=request.data.get('grand_total'),
                contact_email=request.user.email,
            )

            # Set shipping address (uses your existing method)
            order.set_shipping_address(direccion)
            order.save()

            # Create order items from cart items
            for cart_item in cart.items.all():
                OrderItem.objects.create(
                    order=order,
                    variant=cart_item.variant,
                    product_name=cart_item.variant.product.name,
                    variant_name=cart_item.variant.name,
                    sku=cart_item.variant.sku,
                    quantity=cart_item.quantity,
                    price_at_purchase=cart_item.variant.price
                )

            # Clear the cart after order creation
            cart.items.all().delete()

            # Serialize and return the order
            serializer = self.get_serializer(order)
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        except Cart.DoesNotExist:
            return Response(
                {'error': 'Cart not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Direccion.DoesNotExist:
            return Response(
                {'error': 'Shipping address not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

    @action(detail=True, methods=['post'], url_path='create-payment-intent')
    def create_payment_intent(self, request, order_number=None):
        """
        Create a Stripe PaymentIntent for an order.

        This endpoint:
        1. Validates the order is in PENDING status
        2. Creates a Stripe PaymentIntent with the order amount
        3. Creates a Payment record in the database
        4. Returns the client_secret for frontend to complete payment

        Response:
        {
            "client_secret": "pi_xxx_secret_yyy",
            "payment_id": 1,
            "amount": "599.00",
            "publishable_key": "pk_test_..."
        }
        """
        order = self.get_object()  # This now works with both UUID and ID

        # Validate order status
        if order.status != Order.OrderStatus.PENDING:
            return Response(
                {'error': f'Cannot create payment for order with status {order.get_status_display()}'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Check if payment already exists
        if order.payments.filter(status=Payment.PaymentStatus.SUCCEEDED).exists():
            return Response(
                {'error': 'Order already paid'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            # Get Stripe processor
            stripe_processor = PaymentProcessor.objects.get(
                slug='stripe', is_active=True)

            # Create Stripe PaymentIntent
            payment_intent = StripeService.create_payment_intent(
                amount=order.grand_total,
                currency='mxn',
                metadata={
                    'order_number': str(order.order_number),
                    'order_id': order.id,
                    'user_id': order.user.id if order.user else None,
                    'user_email': order.contact_email,
                }
            )

            # Create Payment record
            payment = Payment.objects.create(
                order=order,
                processor=stripe_processor,
                processor_transaction_id=payment_intent.id,
                amount=order.grand_total,
                currency='MXN',
                transaction_type=Payment.TransactionType.CHARGE,
                status=Payment.PaymentStatus.PENDING,
                raw_response=payment_intent.to_dict()
            )

            return Response({
                'client_secret': payment_intent.client_secret,
                'payment_id': payment.id,
                'amount': str(order.grand_total),
                'currency': 'mxn',
                'publishable_key': settings.STRIPE_PUBLISHABLE_KEY,
            }, status=status.HTTP_201_CREATED)

        except PaymentProcessor.DoesNotExist:
            return Response(
                {'error': 'Stripe payment processor not configured'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        except Exception as e:
            return Response(
                {'error': f'Failed to create payment intent: {str(e)}'},
                status=status.HTTP_400_BAD_REQUEST
            )


class OrderItemViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing order items (read-only).
    """
    queryset = OrderItem.objects.select_related('order', 'variant').all()
    serializer_class = OrderItemSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['order']
    search_fields = ['sku', 'product_name']
