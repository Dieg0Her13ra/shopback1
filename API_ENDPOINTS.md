# MAC Shop - API Endpoints

Esta documentación describe todos los endpoints disponibles en la API REST.

## Base URL
```
http://localhost:8000/api/
```

## Autenticación
- URL: `/api/auth/` (Django REST Framework session authentication)

---

## Productos (Products)

### Categorías
- **GET** `/api/categories/` - Listar todas las categorías
- **POST** `/api/categories/` - Crear nueva categoría
- **GET** `/api/categories/{id}/` - Ver detalle de categoría
- **PUT/PATCH** `/api/categories/{id}/` - Actualizar categoría
- **DELETE** `/api/categories/{id}/` - Eliminar categoría

**Filtros:** Búsqueda por name, description

### Opciones de Producto
- **GET** `/api/product-options/` - Listar opciones (Color, Talla, etc.)
- **POST** `/api/product-options/` - Crear nueva opción
- **GET** `/api/product-options/{id}/` - Ver detalle de opción
- **PUT/PATCH** `/api/product-options/{id}/` - Actualizar opción
- **DELETE** `/api/product-options/{id}/` - Eliminar opción

**Filtros:** Búsqueda por name

### Valores de Opciones
- **GET** `/api/product-option-values/` - Listar valores de opciones
- **POST** `/api/product-option-values/` - Crear nuevo valor
- **GET** `/api/product-option-values/{id}/` - Ver detalle
- **PUT/PATCH** `/api/product-option-values/{id}/` - Actualizar valor
- **DELETE** `/api/product-option-values/{id}/` - Eliminar valor

**Filtros:** option (ID), búsqueda por value

### Productos
- **GET** `/api/products/` - Listar todos los productos
- **POST** `/api/products/` - Crear nuevo producto
- **GET** `/api/products/{slug}/` - Ver detalle por slug
- **PUT/PATCH** `/api/products/{slug}/` - Actualizar producto
- **DELETE** `/api/products/{slug}/` - Eliminar producto

**Filtros:** category, is_active, búsqueda por name/description, ordenar por name/created_at

### Variantes
- **GET** `/api/variants/` - Listar todas las variantes
- **POST** `/api/variants/` - Crear nueva variante
- **GET** `/api/variants/{id}/` - Ver detalle de variante
- **PUT/PATCH** `/api/variants/{id}/` - Actualizar variante
- **DELETE** `/api/variants/{id}/` - Eliminar variante

**Filtros:** product, is_active, búsqueda por sku/name, ordenar por price/stock

---

## Carrito de Compras (Shopping)

### Carritos
- **GET** `/api/carts/` - Listar carritos
- **POST** `/api/carts/` - Crear nuevo carrito
- **GET** `/api/carts/{id}/` - Ver detalle de carrito
- **PUT/PATCH** `/api/carts/{id}/` - Actualizar carrito
- **DELETE** `/api/carts/{id}/` - Eliminar carrito
- **POST** `/api/carts/{id}/add_item/` - Agregar item al carrito
  - Body: `{"variant_id": 1, "quantity": 2}`
- **POST** `/api/carts/{id}/remove_item/` - Remover item del carrito
  - Body: `{"item_id": 1}`

**Filtros:** user

### Items del Carrito
- **GET** `/api/cart-items/` - Listar items de carritos
- **POST** `/api/cart-items/` - Crear nuevo item
- **GET** `/api/cart-items/{id}/` - Ver detalle de item
- **PUT/PATCH** `/api/cart-items/{id}/` - Actualizar item
- **DELETE** `/api/cart-items/{id}/` - Eliminar item

**Filtros:** cart

---

## Pedidos (Orders)

### Pedidos
- **GET** `/api/orders/` - Listar todos los pedidos
- **POST** `/api/orders/` - Crear nuevo pedido
- **GET** `/api/orders/{id}/` - Ver detalle de pedido
- **PUT/PATCH** `/api/orders/{id}/` - Actualizar pedido
- **DELETE** `/api/orders/{id}/` - Eliminar pedido

**Filtros:** user, status, búsqueda por order_number/contact_email/tracking_number, ordenar por created_at/grand_total

### Items de Pedido (Read-only)
- **GET** `/api/order-items/` - Listar items de pedidos
- **GET** `/api/order-items/{id}/` - Ver detalle de item

**Filtros:** order, búsqueda por sku/product_name

---

## Pagos (Payments)

### Procesadores de Pago (Read-only)
- **GET** `/api/payment-processors/` - Listar procesadores activos
- **GET** `/api/payment-processors/{id}/` - Ver detalle de procesador

### Pagos
- **GET** `/api/payments/` - Listar todos los pagos
- **POST** `/api/payments/` - Crear nuevo pago
- **GET** `/api/payments/{id}/` - Ver detalle de pago
- **PUT/PATCH** `/api/payments/{id}/` - Actualizar pago
- **DELETE** `/api/payments/{id}/` - Eliminar pago

**Filtros:** order, processor, status, transaction_type, búsqueda por processor_transaction_id, ordenar por created_at/amount

### Métodos de Pago Guardados
- **GET** `/api/stored-payment-methods/` - Listar métodos guardados
- **POST** `/api/stored-payment-methods/` - Crear nuevo método
- **GET** `/api/stored-payment-methods/{id}/` - Ver detalle
- **PUT/PATCH** `/api/stored-payment-methods/{id}/` - Actualizar método
- **DELETE** `/api/stored-payment-methods/{id}/` - Eliminar método

**Filtros:** user, processor, is_default, ordenar por created_at

---

## Envíos (Shipping)

### Países (Read-only)
- **GET** `/api/countries/` - Listar países
- **GET** `/api/countries/{id}/` - Ver detalle de país

**Filtros:** Búsqueda por name/code

### Estados (Read-only)
- **GET** `/api/states/` - Listar estados
- **GET** `/api/states/{id}/` - Ver detalle de estado

**Filtros:** country, búsqueda por name

### Municipios (Read-only)
- **GET** `/api/municipalities/` - Listar municipios
- **GET** `/api/municipalities/{id}/` - Ver detalle de municipio

**Filtros:** state, búsqueda por name

### Ciudades (Read-only)
- **GET** `/api/cities/` - Listar ciudades
- **GET** `/api/cities/{id}/` - Ver detalle de ciudad

**Filtros:** municipality, búsqueda por name

### Códigos Postales (Read-only)
- **GET** `/api/zipcodes/` - Listar códigos postales
- **GET** `/api/zipcodes/{id}/` - Ver detalle de código postal

**Filtros:** municipality, búsqueda por code

### Tipos de Asentamiento (Read-only)
- **GET** `/api/settlement-types/` - Listar tipos de asentamiento
- **GET** `/api/settlement-types/{id}/` - Ver detalle

**Filtros:** Búsqueda por name

### Asentamientos (Read-only)
- **GET** `/api/settlements/` - Listar asentamientos
- **GET** `/api/settlements/{id}/` - Ver detalle de asentamiento

**Filtros:** zipcode, settlement_type, city, búsqueda por name

### Direcciones
- **GET** `/api/direcciones/` - Listar direcciones del usuario
- **POST** `/api/direcciones/` - Crear nueva dirección
- **GET** `/api/direcciones/{id}/` - Ver detalle de dirección
- **PUT/PATCH** `/api/direcciones/{id}/` - Actualizar dirección
- **DELETE** `/api/direcciones/{id}/` - Eliminar dirección

**Filtros:** user, is_default_shipping, is_default_billing, ordenar por is_default_shipping

---

## Notas Generales

### Paginación
Todos los endpoints que retornan listas están paginados con 4 elementos por página.

Parámetros de paginación:
- `?page=1` - Número de página

### Ordenamiento
Endpoints que soportan ordenamiento pueden usar:
- `?ordering=field_name` - Orden ascendente
- `?ordering=-field_name` - Orden descendente

### Búsqueda
Endpoints con búsqueda pueden usar:
- `?search=texto` - Busca en los campos configurados

### Filtros
Los filtros se aplican como parámetros de query:
- `?filter_field=value`
- Múltiples filtros: `?field1=value1&field2=value2`

### Formatos de Respuesta
La API soporta JSON por defecto. Puedes especificar el formato:
- `?format=json`
- `?format=api` (interfaz navegable)

### Permisos
- La mayoría de endpoints requieren autenticación
- Algunos endpoints son read-only para usuarios anónimos
- Los catálogos de shipping son read-only para todos
