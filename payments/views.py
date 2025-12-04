from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status as http_status
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from django.db import transaction

from .models import PaymentProcessor, Payment, StoredPaymentMethod
from .serializers import (PaymentProcessorSerializer, PaymentSerializer,
                          StoredPaymentMethodSerializer)
from .stripe_service import StripeService
from orders.models import Order
import stripe
import logging

logger = logging.getLogger(__name__)


class PaymentProcessorViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing payment processors (read-only).
    """
    queryset = PaymentProcessor.objects.filter(is_active=True)
    serializer_class = PaymentProcessorSerializer


class PaymentViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing payments.
    """
    queryset = Payment.objects.select_related('order', 'processor').all()
    serializer_class = PaymentSerializer
    filter_backends = [DjangoFilterBackend,
                       filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['order', 'processor', 'status', 'transaction_type']
    search_fields = ['processor_transaction_id']
    ordering_fields = ['created_at', 'amount']
    ordering = ['-created_at']


class StoredPaymentMethodViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing stored payment methods.
    """
    queryset = StoredPaymentMethod.objects.select_related(
        'user', 'processor').all()
    serializer_class = StoredPaymentMethodSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['user', 'processor', 'is_default']
    ordering_fields = ['created_at']
    ordering = ['-is_default', '-created_at']


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def stripe_webhook(request):
    """
    Stripe webhook handler.

    CRITICAL: This endpoint MUST verify webhook signatures for security.

    Handles events:
    - payment_intent.succeeded: Mark payment and order as paid
    - payment_intent.payment_failed: Mark payment as failed
    - charge.refunded: Create refund record
    """
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')

    # Verify webhook signature (skip if webhook secret not configured - DEV ONLY!)
    if settings.STRIPE_WEBHOOK_SECRET:
        if not sig_header:
            logger.error('Missing Stripe signature header')
            return Response(
                {'error': 'Missing signature'},
                status=http_status.HTTP_400_BAD_REQUEST
            )

        try:
            event = StripeService.construct_webhook_event(
                payload=payload,
                sig_header=sig_header,
                webhook_secret=settings.STRIPE_WEBHOOK_SECRET
            )
        except stripe.error.SignatureVerificationError as e:
            logger.error(f'Webhook signature verification failed: {str(e)}')
            return Response(
                {'error': 'Invalid signature'},
                status=http_status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            logger.error(f'Webhook error: {str(e)}')
            return Response(
                {'error': str(e)},
                status=http_status.HTTP_400_BAD_REQUEST
            )
    else:
        # DEV MODE: Parse event without verification (NOT SECURE - local testing only)
        logger.warning(
            '⚠️  Webhook signature verification SKIPPED - webhook secret not configured')
        try:
            import json
            event = json.loads(payload.decode('utf-8'))
        except Exception as e:
            logger.error(f'Failed to parse webhook payload: {str(e)}')
            return Response(
                {'error': 'Invalid payload'},
                status=http_status.HTTP_400_BAD_REQUEST
            )

    # Handle different event types
    event_type = event['type']
    event_data = event['data']['object']

    logger.info(f'Received Stripe webhook: {event_type}')

    try:
        with transaction.atomic():
            if event_type == 'payment_intent.succeeded':
                handle_payment_succeeded(event_data)

            elif event_type == 'payment_intent.payment_failed':
                handle_payment_failed(event_data)

            elif event_type == 'charge.refunded':
                handle_charge_refunded(event_data)

            else:
                logger.info(f'Unhandled event type: {event_type}')

    except Exception as e:
        logger.error(f'Error processing webhook {event_type}: {str(e)}')
        # Return 200 to prevent Stripe from retrying
        # Log the error for manual review
        return Response({'error': str(e)}, status=http_status.HTTP_200_OK)

    return Response({'status': 'success'}, status=http_status.HTTP_200_OK)


def handle_payment_succeeded(payment_intent):
    """Handle successful payment."""
    payment_intent_id = payment_intent['id']

    try:
        payment = Payment.objects.get(
            processor_transaction_id=payment_intent_id)

        # Update payment status
        payment.status = Payment.PaymentStatus.SUCCEEDED
        payment.raw_response = payment_intent
        payment.save()

        # Update order status
        order = payment.order
        order.status = Order.OrderStatus.PAID
        order.save()

        logger.info(f'Payment succeeded for order {order.order_number}')

    except Payment.DoesNotExist:
        logger.error(
            f'Payment not found for PaymentIntent {payment_intent_id}')
        raise


def handle_payment_failed(payment_intent):
    """Handle failed payment."""
    payment_intent_id = payment_intent['id']

    try:
        payment = Payment.objects.get(
            processor_transaction_id=payment_intent_id)

        # Update payment status
        payment.status = Payment.PaymentStatus.FAILED
        payment.raw_response = payment_intent
        payment.save()

        logger.info(f'Payment failed for order {payment.order.order_number}')

    except Payment.DoesNotExist:
        logger.error(
            f'Payment not found for PaymentIntent {payment_intent_id}')
        raise


def handle_charge_refunded(charge):
    """Handle refunded charge."""
    # Note: charge.payment_intent contains the PaymentIntent ID
    payment_intent_id = charge.get('payment_intent')

    if not payment_intent_id:
        logger.warning('Refunded charge has no payment_intent')
        return

    try:
        # Find the original payment
        original_payment = Payment.objects.get(
            processor_transaction_id=payment_intent_id)

        # Get refund details
        refund_amount = charge['amount_refunded'] / 100  # Convert from cents
        refund_id = charge['refunds']['data'][0]['id'] if charge.get(
            'refunds', {}).get('data') else charge['id']

        # Create refund payment record
        Payment.objects.create(
            order=original_payment.order,
            processor=original_payment.processor,
            processor_transaction_id=refund_id,
            amount=-refund_amount,  # Negative for refunds
            currency=original_payment.currency,
            transaction_type=Payment.TransactionType.REFUND,
            status=Payment.PaymentStatus.SUCCEEDED,
            raw_response=charge
        )

        logger.info(
            f'Refund processed for order {original_payment.order.order_number}')

    except Payment.DoesNotExist:
        logger.error(
            f'Original payment not found for PaymentIntent {payment_intent_id}')
        raise
