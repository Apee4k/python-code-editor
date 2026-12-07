from flask import Flask, request, jsonify
import subprocess
import tempfile
import os
import signal
import time

app = Flask(__name__)

def execute_python_code(code, test_cases=None, timeout_seconds=5):
    result = {'output': '', 'error': None, 'tests': []}
    
    # Если тестов нет, просто запускаем
    if not test_cases:
        temp_file = None
        try:
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, encoding='utf-8') as f:
                f.write(code)
                temp_file = f.name
            process = subprocess.run(['python3', temp_file], capture_output=True, text=True, timeout=timeout_seconds)
            result['output'] = process.stdout
            if process.stderr:
                result['error'] = process.stderr
        except subprocess.TimeoutExpired:
            result['error'] = "Execution timed out"
        except Exception as e:
            result['error'] = str(e)
        finally:
            if temp_file and os.path.exists(temp_file):
                os.unlink(temp_file)
        return result

    # Прогон тестов
    for i, test in enumerate(test_cases):
        temp_file = None
        try:
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, encoding='utf-8') as f:
                f.write(code)
                temp_file = f.name
            
            process = subprocess.run(
                ['python3', temp_file], 
                input=test.get('input', ''),
                capture_output=True, 
                text=True, 
                timeout=timeout_seconds
            )
            
            actual_output = process.stdout.strip()
            expected_output = test.get('expected_output', '').strip()
            passed = (actual_output == expected_output)
            
            result['tests'].append({
                'test_num': i + 1,
                'input': test.get('input', ''),
                'expected': expected_output,
                'actual': actual_output,
                'passed': passed,
                'error': process.stderr if process.stderr else None
            })
        except subprocess.TimeoutExpired:
            result['tests'].append({'test_num': i + 1, 'passed': False, 'error': f"Execution timed out"})
        except Exception as e:
            result['tests'].append({'test_num': i + 1, 'passed': False, 'error': str(e)})
        finally:
            if temp_file and os.path.exists(temp_file):
                os.unlink(temp_file)
                
    return result

@app.route('/run', methods=['POST'])
def run_code():
    data = request.get_json()
    code = data.get('code', '')
    test_cases = data.get('test_cases', None)

    if len(code) > 10000:
        return jsonify({'error': 'Code too long'}), 400

    result = execute_python_code(code, test_cases)
    return jsonify(result), 200

@app.route('/health', methods=['GET'])
def health():
    return {'status': 'ok'}, 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000)