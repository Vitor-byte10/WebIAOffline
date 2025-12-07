"""
Sandbox seguro para ejecutar código Python
Limita recursos y módulos peligrosos
"""

import sys
import io
import signal
import contextlib
from typing import Dict, List, Any, Tuple
import multiprocessing
import traceback

class CodeExecutionTimeout(Exception):
    """Excepción para timeout de ejecución"""
    pass

def timeout_handler(signum, frame):
    """Handler para timeout"""
    raise CodeExecutionTimeout("⏱️ Tiempo de ejecución excedido (5 segundos)")

class SecureSandbox:
    """Sandbox seguro para ejecutar código Python"""
    
    # Módulos prohibidos por seguridad
    BLOCKED_MODULES = {
        'os', 'sys', 'subprocess', 'socket', 'urllib', 'shutil',
        'requests', 'http', 'ftplib', 'telnetlib', 'webbrowser',
        'pickle', 'shelve', 'dbm', 'sqlite3', 'multiprocessing',
        '__builtin__', '__builtins__', 'builtins', 'importlib',
        'eval', 'exec', 'compile', '__import__'
    }
    
    # Builtins permitidos (whitelist)
    ALLOWED_BUILTINS = {
        'abs', 'all', 'any', 'ascii', 'bin', 'bool', 'chr',
        'dict', 'divmod', 'enumerate', 'filter', 'float', 'format',
        'frozenset', 'hash', 'hex', 'int', 'isinstance', 'issubclass',
        'iter', 'len', 'list', 'map', 'max', 'min', 'next', 'oct',
        'ord', 'pow', 'print', 'range', 'reversed', 'round', 'set',
        'slice', 'sorted', 'str', 'sum', 'tuple', 'type', 'zip',
        'input', 'ValueError', 'TypeError', 'IndexError', 'KeyError',
        'ZeroDivisionError', 'Exception', 'StopIteration'
    }
    
    def __init__(self, timeout=5, max_memory_mb=50):
        self.timeout = timeout
        self.max_memory_mb = max_memory_mb
    
    def create_safe_builtins(self):
        """Crea diccionario de builtins seguros"""
        safe_builtins = {}
        for name in self.ALLOWED_BUILTINS:
            if hasattr(__builtins__, name):
                safe_builtins[name] = getattr(__builtins__, name)
        return safe_builtins
    
    def validate_imports(self, code: str) -> Tuple[bool, str]:
        """Valida que no se usen módulos prohibidos"""
        import re
        
        # Buscar imports
        import_pattern = r'^\s*(?:import|from)\s+(\w+)'
        matches = re.findall(import_pattern, code, re.MULTILINE)
        
        for module in matches:
            if module in self.BLOCKED_MODULES:
                return False, f"❌ Módulo prohibido: '{module}'"
        
        # Buscar intentos de evasión
        dangerous_patterns = [
            (r'__import__', 'Intento de import dinámico'),
            (r'eval\s*\(', 'Uso de eval() no permitido'),
            (r'exec\s*\(', 'Uso de exec() no permitido'),
            (r'compile\s*\(', 'Uso de compile() no permitido'),
            (r'globals\s*\(', 'Acceso a globals() restringido'),
            (r'locals\s*\(', 'Acceso a locals() restringido'),
        ]
        
        for pattern, message in dangerous_patterns:
            if re.search(pattern, code):
                return False, f"❌ {message}"
        
        return True, ""
    
    def execute(self, code: str, input_data: List[str] = None) -> Dict[str, Any]:
        """
        Ejecuta código en sandbox seguro
        
        Args:
            code: Código Python a ejecutar
            input_data: Lista de inputs simulados
        
        Returns:
            Dict con resultado de ejecución
        """
        # Validar imports
        is_valid, error_msg = self.validate_imports(code)
        if not is_valid:
            return {
                'success': False,
                'output': '',
                'error': error_msg,
                'execution_time': 0
            }
        
        # Preparar inputs simulados
        if input_data:
            input_iterator = iter(input_data)
            def mock_input(prompt=''):
                try:
                    value = next(input_iterator)
                    print(f"{prompt}{value}")  # Mostrar input en output
                    return value
                except StopIteration:
                    raise EOFError("No hay más inputs disponibles")
        else:
            def mock_input(prompt=''):
                raise EOFError("Input no disponible en modo evaluación")
        
        # Crear namespace seguro
        safe_globals = {
            '__builtins__': self.create_safe_builtins(),
            'input': mock_input,
        }
        
        # Capturar output
        output_buffer = io.StringIO()
        error_buffer = io.StringIO()
        
        try:
            import time
            start_time = time.time()
            
            # Configurar timeout (solo en Linux/Mac)
            if sys.platform != 'win32':
                signal.signal(signal.SIGALRM, timeout_handler)
                signal.alarm(self.timeout)
            
            # Ejecutar código
            with contextlib.redirect_stdout(output_buffer):
                with contextlib.redirect_stderr(error_buffer):
                    exec(code, safe_globals)
            
            # Cancelar timeout
            if sys.platform != 'win32':
                signal.alarm(0)
            
            execution_time = time.time() - start_time
            
            output = output_buffer.getvalue()
            
            return {
                'success': True,
                'output': output.strip() if output else '',
                'error': None,
                'execution_time': round(execution_time, 3)
            }
        
        except CodeExecutionTimeout:
            return {
                'success': False,
                'output': output_buffer.getvalue(),
                'error': '⏱️ Tiempo de ejecución excedido (5 segundos)',
                'execution_time': self.timeout
            }
        
        except Exception as e:
            error_output = error_buffer.getvalue()
            if not error_output:
                error_output = f"{type(e).__name__}: {str(e)}"
            
            return {
                'success': False,
                'output': output_buffer.getvalue(),
                'error': error_output.strip(),
                'execution_time': 0
            }
        
        finally:
            # Limpiar
            if sys.platform != 'win32':
                signal.alarm(0)
            output_buffer.close()
            error_buffer.close()
    
    def execute_with_test(self, code: str, test_input: List[str], expected_output: str) -> Dict[str, Any]:
        """
        Ejecuta código con un test case específico
        
        Args:
            code: Código a ejecutar
            test_input: Inputs del test
            expected_output: Output esperado
        
        Returns:
            Dict con resultado y comparación
        """
        result = self.execute(code, test_input)
        
        if result['success']:
            actual_output = result['output'].strip()
            expected = expected_output.strip()
            
            # Comparación exacta
            passed = actual_output == expected
            
            result['test_passed'] = passed
            result['expected_output'] = expected
            result['actual_output'] = actual_output
            
            if not passed:
                result['difference'] = f"Esperado: '{expected}' | Obtenido: '{actual_output}'"
        else:
            result['test_passed'] = False
            result['expected_output'] = expected_output
            result['actual_output'] = ''
        
        return result


# Función auxiliar para uso rápido
def execute_code_safe(code: str, input_data: List[str] = None, timeout: int = 5) -> Dict[str, Any]:
    """Ejecuta código de forma segura (función helper)"""
    sandbox = SecureSandbox(timeout=timeout)
    return sandbox.execute(code, input_data)