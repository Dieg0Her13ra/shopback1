"""
URL configuration for mac_shop project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from shipping.views import (CountryViewSet, StateViewSet, MunicipalityViewSet,
                            CityViewSet, ZipcodeViewSet, SettlementTypeViewSet,
                            SettlementViewSet, DireccionViewSet)
from payments.views import (PaymentProcessorViewSet, PaymentViewSet,
                            StoredPaymentMethodViewSet, stripe_webhook)
from orders.views import OrderViewSet, OrderItemViewSet
from shopping.views import CartViewSet, CartItemViewSet
from products.views import (CategoryViewSet, ProductOptionViewSet,
                            ProductOptionValueViewSet, ProductViewSet, VariantViewSet)
from django.contrib import admin
from django.urls import include, path

from rest_framework import routers
from rest_framework_simplejwt.views import (
    TokenRefreshView,
    TokenVerifyView,
)

from mac_shop.serializers import EmailTokenObtainPairSerializer
from mac_shop.views import UserViewSet
from rest_framework_simplejwt.views import TokenObtainPairView


class EmailTokenObtainPairView(TokenObtainPairView):
    serializer_class = EmailTokenObtainPairSerializer


# Import all viewsets

router = routers.DefaultRouter()

# User endpoint
router.register(r'users', UserViewSet, basename='user')

# Products app
router.register(r'categories', CategoryViewSet)
router.register(r'product-options', ProductOptionViewSet)
router.register(r'product-option-values', ProductOptionValueViewSet)
router.register(r'products', ProductViewSet)
router.register(r'variants', VariantViewSet)

# Shopping app
router.register(r'carts', CartViewSet)
router.register(r'cart-items', CartItemViewSet)

# Orders app
router.register(r'orders', OrderViewSet)
router.register(r'order-items', OrderItemViewSet)

# Payments app
router.register(r'payment-processors', PaymentProcessorViewSet)
router.register(r'payments', PaymentViewSet)
router.register(r'stored-payment-methods', StoredPaymentMethodViewSet)

# Shipping app
router.register(r'countries', CountryViewSet)
router.register(r'states', StateViewSet)
router.register(r'municipalities', MunicipalityViewSet)
router.register(r'cities', CityViewSet)
router.register(r'zipcodes', ZipcodeViewSet)
router.register(r'settlement-types', SettlementTypeViewSet)
router.register(r'settlements', SettlementViewSet)
router.register(r'direcciones', DireccionViewSet)

urlpatterns = [
    path('admin/', admin.site.urls),
    # REST API
    path('api/', include(router.urls)),
    # REST API session auth (browsable API)
    path('api/auth/', include('rest_framework.urls', namespace='rest_framework')),
    # JWT Authentication endpoints
    path('api/token/', EmailTokenObtainPairView.as_view(),
         name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/token/verify/', TokenVerifyView.as_view(), name='token_verify'),
    # Stripe Webhook
    path('api/payments/stripe/webhook/', stripe_webhook, name='stripe_webhook'),
]
