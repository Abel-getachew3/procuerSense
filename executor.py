import traceback

def extract_code_from_response(response_text):
    start_token = '```python'
    end_token = '```'
    if start_token in response_text:
        start = response_text.index(start_token) + len(start_token)
        end = response_text.find(end_token, start)
        if end != -1:
            return response_text[start:end].strip()
    return response_text

def safe_exec(code, globals_dict):
    local_vars = {}
    try:
        exec(code, globals_dict, local_vars)
        result = local_vars.get('result', None)
        fig = local_vars.get('fig', None)
        return {'ok': True, 'result': result, 'fig': fig, 'error': None}
    except Exception:
        tb = traceback.format_exc()
        return {'ok': False, 'result': None, 'fig': None, 'error': tb}

def run_with_retry(response_text, globals_dict, max_retries=2):
    code = extract_code_from_response(response_text)
    attempt = 0
    last_error = None
    while attempt <= max_retries:
        res = safe_exec(code, globals_dict)
        if res['ok']:
            return res
        last_error = res['error']
        attempt += 1
    return {'ok': False, 'result': None, 'fig': None, 'error': last_error}
