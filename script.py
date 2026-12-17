import os
import ast

def analyze_routers():
    routers_dir = 'backend/api/routers'
    files = [f for f in os.listdir(routers_dir) if f.endswith('.py') and f != '__init__.py']
    
    print('| Endpoint | Router | HTTP Method | response_model | StandardResponse | Request validation | Authentication | Proper status codes | Placeholder | Production ready |')
    print('|---|---|---|---|---|---|---|---|---|---|')
    
    for file in sorted(files):
        router_name = file.replace('.py', '').title()
        path = os.path.join(routers_dir, file)
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        tree = ast.parse(content)
        
        for node in ast.walk(tree):
            if isinstance(node, ast.AsyncFunctionDef) or isinstance(node, ast.FunctionDef):
                for decorator in node.decorator_list:
                    if isinstance(decorator, ast.Call) and isinstance(decorator.func, ast.Attribute):
                        if decorator.func.attr in ['get', 'post', 'put', 'delete', 'patch']:
                            method = decorator.func.attr.upper()
                            endpoint_path = decorator.args[0].value if decorator.args else 'Unknown'
                            
                            has_response_model = 'No'
                            standard_resp = 'No'
                            proper_status = 'No'
                            for kw in decorator.keywords:
                                if kw.arg == 'response_model':
                                    has_response_model = 'Yes'
                                    val = ast.unparse(kw.value)
                                    if 'StandardResponse' in val:
                                        standard_resp = 'Yes'
                                if kw.arg == 'status_code':
                                    proper_status = 'Yes'
                                    
                            req_val = 'No'
                            if node.args.args or node.args.kwonlyargs:
                                req_val = 'Yes'
                                
                            auth = 'No'
                            for arg in node.args.args + node.args.kwonlyargs:
                                if getattr(arg, 'annotation', None) and 'Depends' in ast.unparse(arg.annotation):
                                    auth = 'Yes'
                                    
                            is_placeholder = 'No'
                            source = ast.unparse(node)
                            if 'return {\'message\':' in source or 'return {\"message\":' in source:
                                is_placeholder = 'Yes'
                            if len(source.split('\n')) <= 3 and 'return' in source and 'get_status' not in source and 'generate_report' not in source and 'extract_exif' not in source and 'estimate_height' not in source and 'success_response' not in source and 'process_gps' not in source:
                                is_placeholder = 'Yes'
                                    
                            prod = 'Yes' if is_placeholder == 'No' and has_response_model == 'Yes' else 'No'
                            
                            print(f'| {endpoint_path} | {router_name} | {method} | {has_response_model} | {standard_resp} | {req_val} | {auth} | {proper_status} | {is_placeholder} | {prod} |')

analyze_routers()
