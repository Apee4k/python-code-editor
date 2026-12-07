import requests
import time
import os

SANDBOX_URL = os.environ.get('SANDBOX_URL', 'http://sandbox:8000/run')

def execute_python_code(code, test_cases=None, timeout_seconds=10):
    result = {
        'output': '',
        'error': None,
        'execution_time': 0,
        'tests': []
    }

    start_time = time.time()

    try:
        payload = {'code': code}
        
        # Если есть тесты, добавляем их в запрос к песочнице
        if test_cases:
            payload['test_cases'] = test_cases
            print(f"DEBUG: Отправка в песочницу с тестами: {payload}") # Отладка
        
        response = requests.post(
            SANDBOX_URL,
            json=payload,
            timeout=timeout_seconds
        )

        if response.status_code == 200:
            data = response.json()
            result['output'] = data.get('output', '')
            result['error'] = data.get('error')
            result['tests'] = data.get('tests', []) # Получаем результаты тестов
        else:
            result['error'] = f"Sandbox returned status code {response.status_code}"

    except requests.exceptions.Timeout:
        result['error'] = "Execution timed out (sandbox request timeout)"
    except requests.exceptions.ConnectionError:
        result['error'] = "Failed to connect to sandbox service"
    except Exception as e:
        result['error'] = f"Internal backend error: {str(e)}"

    result['execution_time'] = round(time.time() - start_time, 3)
    return result