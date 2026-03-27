# Запуск

```bash
docker compose up --build
```

# Примеры запросов

## 1. Запрос без API ключа (ошибка аутентификации)

**Запрос:**
```bash
curl -X POST "http://localhost:8000/api/v1/payments" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: test-001" \
  -d '{
    "amount": 100.5,
    "currency": "RUB",
    "description": "test payment",
    "meta": {"order_id": "order-123"},
    "webhook_url": "https://webhook.site/your-id"
  }'
```

**Ответ:**
```json
{
  "detail": "Not authenticated"
}
```

---

## 2. Создание платежа с корректным API ключом

**Запрос:**
```bash
curl -X POST "http://localhost:8000/api/v1/payments" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: test-002" \
  -H "X-API-Key: verysecretkey" \
  -d '{
    "amount": 100.5,
    "currency": "RUB",
    "description": "test payment",
    "meta": {"order_id": "order-123"},
    "webhook_url": "https://webhook.site/your-id"
  }'
```

**Ответ:**
```json
{
  "payment_id": 1,
  "status": "pending",
  "created_at": "2026-03-27T23:03:08.175686"
}
```

---

## 3. Получение статуса платежа

**Запрос:**
```bash
curl -X GET "http://localhost:8000/api/v1/payments/1" \
  -H "X-API-Key: verysecretkey"
```

**Ответ:**
```json
{
  "payment_id": 1,
  "status": "succeeded",
  "amount": 100.5,
  "currency": "RUB",
  "description": "test payment",
  "meta": {"order_id": "order-123"}
}
```

---

## 4. Дублирующийся запрос с тем же Idempotency-Key

**Запрос:**
```bash
curl -X POST "http://localhost:8000/api/v1/payments" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: test-002" \
  -H "X-API-Key: verysecretkey" \
  -d '{
    "amount": 100.5,
    "currency": "RUB",
    "description": "test payment",
    "meta": {"order_id": "order-123"},
    "webhook_url": "https://webhook.site/your-id"
  }'
```

**Ответ:**
```json
{
  "detail": "Payment with the same idempotency key already exists."
}
```

*При необходимости можно заменить на успешный ответ с атрибутами уже созданного платежа.*
