"""
Stripe Service Layer
Wraps Stripe API calls for payment processing.
"""

import stripe
from django.conf import settings
from decimal import Decimal
from typing import Optional, Dict, Any

# Initialize Stripe with secret key
stripe.api_key = settings.STRIPE_SECRET_KEY


class StripeService:
    """
    Service class to handle all Stripe API interactions.
    """

    @staticmethod
    def create_payment_intent(
        amount: Decimal,
        currency: str = 'mxn',
        metadata: Optional[Dict[str, Any]] = None,
        customer_id: Optional[str] = None,
        payment_method_id: Optional[str] = None,
    ) -> stripe.PaymentIntent:
        """
        Create a Stripe PaymentIntent.

        Args:
            amount: Amount in decimal (e.g., 599.00)
            currency: Currency code (default: mxn)
            metadata: Additional data to attach to the payment
            customer_id: Stripe customer ID (for saved cards)
            payment_method_id: Stripe payment method ID (for saved cards)

        Returns:
            Stripe PaymentIntent object
        """
        # Stripe expects amount in cents (smallest currency unit)
        amount_cents = int(amount * 100)

        params = {
            'amount': amount_cents,
            'currency': currency.lower(),
            'metadata': metadata or {},
            'automatic_payment_methods': {
                'enabled': True,
            },
        }

        # Add customer if provided (for saved cards)
        if customer_id:
            params['customer'] = customer_id

        # Add payment method if provided (for saved cards)
        if payment_method_id:
            params['payment_method'] = payment_method_id
            # Don't auto-confirm when using saved card
            params['confirm'] = False

        return stripe.PaymentIntent.create(**params)

    @staticmethod
    def retrieve_payment_intent(payment_intent_id: str) -> stripe.PaymentIntent:
        """
        Retrieve a PaymentIntent by ID.
        """
        return stripe.PaymentIntent.retrieve(payment_intent_id)

    @staticmethod
    def confirm_payment_intent(
        payment_intent_id: str,
        payment_method_id: Optional[str] = None
    ) -> stripe.PaymentIntent:
        """
        Confirm a PaymentIntent (used for saved cards).
        """
        params = {}
        if payment_method_id:
            params['payment_method'] = payment_method_id

        return stripe.PaymentIntent.confirm(payment_intent_id, **params)

    @staticmethod
    def create_customer(
        email: str,
        name: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> stripe.Customer:
        """
        Create a Stripe Customer for storing payment methods.

        Args:
            email: Customer email
            name: Customer name
            metadata: Additional data

        Returns:
            Stripe Customer object
        """
        params = {
            'email': email,
            'metadata': metadata or {},
        }

        if name:
            params['name'] = name

        return stripe.Customer.create(**params)

    @staticmethod
    def retrieve_customer(customer_id: str) -> stripe.Customer:
        """
        Retrieve a Stripe Customer by ID.
        """
        return stripe.Customer.retrieve(customer_id)

    @staticmethod
    def attach_payment_method(
        payment_method_id: str,
        customer_id: str
    ) -> stripe.PaymentMethod:
        """
        Attach a PaymentMethod to a Customer (save card).

        Args:
            payment_method_id: Stripe payment method ID
            customer_id: Stripe customer ID

        Returns:
            Stripe PaymentMethod object
        """
        return stripe.PaymentMethod.attach(
            payment_method_id,
            customer=customer_id
        )

    @staticmethod
    def detach_payment_method(payment_method_id: str) -> stripe.PaymentMethod:
        """
        Detach a PaymentMethod from a Customer (remove saved card).
        """
        return stripe.PaymentMethod.detach(payment_method_id)

    @staticmethod
    def list_payment_methods(customer_id: str, type: str = 'card') -> list:
        """
        List all PaymentMethods for a Customer.

        Args:
            customer_id: Stripe customer ID
            type: Payment method type (default: 'card')

        Returns:
            List of PaymentMethod objects
        """
        return stripe.PaymentMethod.list(
            customer=customer_id,
            type=type
        ).data

    @staticmethod
    def create_refund(
        payment_intent_id: str,
        amount: Optional[Decimal] = None,
        reason: Optional[str] = None
    ) -> stripe.Refund:
        """
        Create a refund for a payment.

        Args:
            payment_intent_id: Stripe PaymentIntent ID
            amount: Amount to refund in decimal (None = full refund)
            reason: Reason for refund

        Returns:
            Stripe Refund object
        """
        params = {
            'payment_intent': payment_intent_id,
        }

        if amount:
            params['amount'] = int(amount * 100)  # Convert to cents

        if reason:
            params['reason'] = reason

        return stripe.Refund.create(**params)

    @staticmethod
    def construct_webhook_event(
        payload: bytes,
        sig_header: str,
        webhook_secret: str
    ) -> stripe.Event:
        """
        Verify and construct a webhook event from Stripe.
        CRITICAL: Always verify webhook signatures for security.

        Args:
            payload: Raw request body
            sig_header: Stripe-Signature header value
            webhook_secret: Webhook signing secret

        Returns:
            Verified Stripe Event object

        Raises:
            stripe.error.SignatureVerificationError: If signature is invalid
        """
        return stripe.Webhook.construct_event(
            payload, sig_header, webhook_secret
        )
