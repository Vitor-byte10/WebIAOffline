"""
Analizador de buenas prácticas PEP 8
Otorga hasta 10 puntos por seguir estándares
"""

import re
import ast
from typing import Dict, List, Tuple

class PEP8Checker:
    """Verifica cumplimiento de PEP 8 y buenas prácticas"""
    
    def __init__(self):
        self.score = 0
        self.max_score = 10
        self.issues = []
        self.recommendations = []
    
    def check_code(self, code: str) -> Dict:
        """
        Analiza código y retorna score de buenas prácticas
        
        Returns:
            Dict con score y feedback
        """
        self.score = 0
        self.issues = []
        self.recommendations = []
        
        lines = code.split('\n')
        
        # Verificaciones (cada una suma puntos)
        self._check_line_length(lines)           # 2 puntos
        self._check_indentation(lines)           # 2 puntos
        self._check_naming_conventions(code)     # 2 puntos
        self._check_documentation(code)          # 2 puntos
        self._check_whitespace(lines)            # 1 punto
        self._check_imports(lines)               # 1 punto
        
        # Calcular score final
        final_score = min(self.score, self.max_score)
        
        return {
            'score': final_score,
            'max_score': self.max_score,
            'percentage': (final_score / self.max_score) * 100,
            'issues': self.issues,
            'recommendations': self.recommendations
        }
    
    def _check_line_length(self, lines: List[str]):
        """Verifica que las líneas no excedan 79 caracteres"""
        long_lines = 0
        for i, line in enumerate(lines, 1):
            if len(line) > 79:
                long_lines += 1
                if long_lines == 1:  # Solo reportar la primera
                    self.issues.append(f"Línea {i} excede 79 caracteres ({len(line)} chars)")
        
        if long_lines == 0:
            self.score += 2
        elif long_lines <= 2:
            self.score += 1
            self.recommendations.append("Mantén las líneas bajo 79 caracteres (PEP 8)")
        else:
            self.recommendations.append("Múltiples líneas muy largas. Considera dividirlas.")
    
    def _check_indentation(self, lines: List[str]):
        """Verifica indentación consistente (4 espacios)"""
        inconsistent = False
        uses_tabs = False
        
        for i, line in enumerate(lines, 1):
            if not line.strip():
                continue
            
            # Detectar tabs
            if '\t' in line:
                uses_tabs = True
                self.issues.append(f"Línea {i}: Usa tabs en lugar de espacios")
                break
            
            # Detectar espacios inconsistentes
            leading_spaces = len(line) - len(line.lstrip(' '))
            if leading_spaces > 0 and leading_spaces % 4 != 0:
                inconsistent = True
                break
        
        if not uses_tabs and not inconsistent:
            self.score += 2
        elif not uses_tabs:
            self.score += 1
            self.recommendations.append("Usa indentación de 4 espacios consistentemente")
        else:
            self.recommendations.append("Usa 4 espacios para indentar, no tabs (PEP 8)")
    
    def _check_naming_conventions(self, code: str):
        """Verifica convenciones de nombres"""
        try:
            tree = ast.parse(code)
            
            # Variables y funciones (snake_case)
            good_names = 0
            bad_names = 0
            
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    if self._is_snake_case(node.name):
                        good_names += 1
                    else:
                        bad_names += 1
                        if bad_names == 1:  # Solo reportar el primero
                            self.issues.append(f"Función '{node.name}' no sigue snake_case")
                
                elif isinstance(node, ast.ClassDef):
                    if self._is_pascal_case(node.name):
                        good_names += 1
                    else:
                        bad_names += 1
                        if bad_names == 1:
                            self.issues.append(f"Clase '{node.name}' no sigue PascalCase")
            
            if bad_names == 0 and good_names > 0:
                self.score += 2
            elif good_names > bad_names:
                self.score += 1
                self.recommendations.append("Usa snake_case para funciones y PascalCase para clases")
        
        except SyntaxError:
            pass
    
    def _check_documentation(self, code: str):
        """Verifica presencia de docstrings"""
        try:
            tree = ast.parse(code)
            
            functions_with_docs = 0
            functions_without_docs = 0
            
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                    if ast.get_docstring(node):
                        functions_with_docs += 1
                    else:
                        functions_without_docs += 1
            
            total_functions = functions_with_docs + functions_without_docs
            
            if total_functions == 0:
                self.score += 1  # No hay funciones, pero no penalizar
            elif functions_without_docs == 0:
                self.score += 2
            elif functions_with_docs > functions_without_docs:
                self.score += 1
                self.recommendations.append("Agrega docstrings a todas las funciones y clases")
            else:
                self.recommendations.append("Documenta tu código con docstrings (PEP 257)")
        
        except SyntaxError:
            pass
    
    def _check_whitespace(self, lines: List[str]):
        """Verifica espacios en blanco correctos"""
        issues_count = 0
        
        for i, line in enumerate(lines, 1):
            # Espacios al final de línea
            if line.rstrip() != line and line.strip():
                issues_count += 1
            
            # Múltiples espacios en blanco consecutivos (excepto indentación)
            stripped = line.lstrip()
            if '  ' in stripped and stripped:  # Dos o más espacios
                issues_count += 1
        
        if issues_count == 0:
            self.score += 1
        else:
            self.recommendations.append("Evita espacios innecesarios al final o dentro de líneas")
    
    def _check_imports(self, lines: List[str]):
        """Verifica organización de imports"""
        import_lines = [i for i, line in enumerate(lines) if line.strip().startswith(('import ', 'from '))]
        
        if not import_lines:
            self.score += 1  # No hay imports, pero no penalizar
            return
        
        # Verificar que imports estén al inicio
        first_code_line = None
        for i, line in enumerate(lines):
            stripped = line.strip()
            if stripped and not stripped.startswith('#') and not stripped.startswith(('import', 'from')):
                first_code_line = i
                break
        
        if first_code_line and any(i > first_code_line for i in import_lines):
            self.recommendations.append("Coloca todos los imports al inicio del archivo")
        else:
            self.score += 1
    
    def _is_snake_case(self, name: str) -> bool:
        """Verifica si un nombre está en snake_case"""
        return bool(re.match(r'^[a-z_][a-z0-9_]*$', name))
    
    def _is_pascal_case(self, name: str) -> bool:
        """Verifica si un nombre está en PascalCase"""
        return bool(re.match(r'^[A-Z][a-zA-Z0-9]*$', name))


# Función auxiliar
def check_pep8(code: str) -> Dict:
    """Verifica PEP 8 en código (función helper)"""
    checker = PEP8Checker()
    return checker.check_code(code)