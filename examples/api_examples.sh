#!/bin/bash

# Примеры использования REST API для мониторинга устройств

BASE_URL="http://localhost:8000"

echo "=== Проверка доступности сервера ==="
curl -s -o /dev/null -w "HTTP Status: %{http_code}\n" "${BASE_URL}/health"
echo -e "\n"

echo "=== Создание устройств ==="

# Создание первого устройства
echo "Создание устройства: Google DNS"
RESPONSE=$(curl -s -w "\nHTTP_STATUS:%{http_code}" -X POST "${BASE_URL}/devices/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Google DNS",
    "address": "8.8.8.8",
    "device_type": "dns_server"
  }')
HTTP_STATUS=$(echo "$RESPONSE" | grep "HTTP_STATUS" | cut -d: -f2)
BODY=$(echo "$RESPONSE" | sed '/HTTP_STATUS/d')
echo "HTTP Status: $HTTP_STATUS"
echo "Response: $BODY"
echo -e "\n"

# Создание второго устройства
echo "Создание устройства: Cloudflare DNS"
RESPONSE=$(curl -s -w "\nHTTP_STATUS:%{http_code}" -X POST "${BASE_URL}/devices/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Cloudflare DNS",
    "address": "1.1.1.1",
    "device_type": "dns_server"
  }')
HTTP_STATUS=$(echo "$RESPONSE" | grep "HTTP_STATUS" | cut -d: -f2)
BODY=$(echo "$RESPONSE" | sed '/HTTP_STATUS/d')
echo "HTTP Status: $HTTP_STATUS"
echo "Response: $BODY"
echo -e "\n"

# Создание третьего устройства (веб-сайт)
echo "Создание устройства: Google"
RESPONSE=$(curl -s -w "\nHTTP_STATUS:%{http_code}" -X POST "${BASE_URL}/devices/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Google",
    "address": "https://www.google.com",
    "device_type": "web_server"
  }')
HTTP_STATUS=$(echo "$RESPONSE" | grep "HTTP_STATUS" | cut -d: -f2)
BODY=$(echo "$RESPONSE" | sed '/HTTP_STATUS/d')
echo "HTTP Status: $HTTP_STATUS"
echo "Response: $BODY"
echo -e "\n"

echo "=== Получение списка всех устройств ==="
curl -X GET "${BASE_URL}/devices/" | python3 -m json.tool 2>/dev/null || curl -X GET "${BASE_URL}/devices/"

echo -e "\n\n"

echo "=== Получение устройства по ID ==="
curl -X GET "${BASE_URL}/devices/1" | python3 -m json.tool 2>/dev/null || curl -X GET "${BASE_URL}/devices/1"

echo -e "\n\n"

echo "=== Обновление устройства ==="
curl -X PATCH "${BASE_URL}/devices/1" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Google Public DNS",
    "device_type": "dns"
  }' | python3 -m json.tool 2>/dev/null || curl -X PATCH "${BASE_URL}/devices/1" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Google Public DNS",
    "device_type": "dns"
  }'

echo -e "\n\n"

echo "=== Запуск задачи мониторинга ==="
curl -X POST "${BASE_URL}/tasks/run" | python3 -m json.tool 2>/dev/null || curl -X POST "${BASE_URL}/tasks/run"

echo -e "\n\n"

echo "=== Health check ==="
curl -X GET "${BASE_URL}/health" | python3 -m json.tool 2>/dev/null || curl -X GET "${BASE_URL}/health"

echo -e "\n\n"

echo "=== Удаление устройства ==="
# curl -X DELETE "${BASE_URL}/devices/1"

