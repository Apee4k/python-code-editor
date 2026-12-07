import requests

url = 'http://sandbox:8000/run'
payload = {
    'code': 'print("Hello world!")',
    'test_cases': [
        {'input': '', 'expected_output': 'Hello world!'}
    ]
}

try:
    response = requests.post(url, json=payload)
    print("Статус код:", response.status_code)
    print("Ответ от песочницы:", response.json())
except Exception as e:
    print("Ошибка подключения:", e)