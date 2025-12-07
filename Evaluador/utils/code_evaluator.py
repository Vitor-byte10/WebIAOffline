"""
Motor de Evaluación Completo de Código Python
Implementa los 6 pasos obligatorios con distribución 20+30+40+10 = 100 puntos
"""

import ast
import json
import time
from typing import Dict, List, Any, Tuple
from datetime import datetime

from .sandbox import SecureSandbox
from .pep8_checker import PEP8Checker


class CodeEvaluator:
    """
    Evaluador completo de código Python
    
    DISTRIBUCIÓN DE PUNTOS:
    - PASO 1: Validación sintaxis (AST) → 20 puntos
    - PASO 2-3: Ejecución + Test Cases → 30 puntos ejecución + 40 puntos tests
    - PASO 4: Validación outputs (incluido en tests)
    - PASO 5: Análisis PEP 8 → 10 puntos
    - PASO 6: Retroalimentación personalizada
    
    Total: 100 puntos
    """
    
    def __init__(self):
        self.sandbox = SecureSandbox(timeout=5)
        self.pep8_checker = PEP8Checker()
        self.score_breakdown = {
            'syntax': 0,
            'execution': 0,
            'test_cases': 0,
            'best_practices': 0
        }
        self.feedback = []
        self.detailed_results = {}
    
    def evaluate_complete(self, code: str, test_cases_json: str, exercise_id: int = None) -> Dict[str, Any]:
        """
        Evaluación completa de código con los 6 pasos
        
        Args:
            code: Código Python a evaluar
            test_cases_json: String JSON con test cases
            exercise_id: ID del ejercicio (opcional)
        
        Returns:
            Dict con resultados completos de evaluación
        """
        start_time = time.time()
        
        # Resetear estado
        self.score_breakdown = {
            'syntax': 0,
            'execution': 0,
            'test_cases': 0,
            'best_practices': 0
        }
        self.feedback = []
        self.detailed_results = {}
        
        # ==================== PASO 1: VALIDACIÓN SINTAXIS (20 puntos) ====================
        syntax_result = self._step1_validate_syntax(code)
        if not syntax_result['valid']:
            # Si hay error de sintaxis, retornar inmediatamente
            return self._build_final_result(
                total_score=0,
                status='error',
                execution_time=time.time() - start_time
            )
        
        # ==================== PASO 2: SANDBOX + PASO 3: EJECUCIÓN (30 puntos) ====================
        execution_result = self._step2_3_execute_with_tests(code, test_cases_json)
        
        # ==================== PASO 4: VALIDACIÓN OUTPUTS (incluido en tests - 40 puntos) ====================
        # Ya está incluido en _step2_3_execute_with_tests
        
        # ==================== PASO 5: ANÁLISIS PEP 8 (10 puntos) ====================
        pep8_result = self._step5_check_best_practices(code)
        
        # ==================== PASO 6: RETROALIMENTACIÓN PERSONALIZADA ====================
        self._step6_generate_feedback(execution_result, pep8_result)
        
        # Calcular tiempo total
        execution_time = time.time() - start_time
        
        # Determinar status final
        total_score = sum(self.score_breakdown.values())
        if total_score >= 60:
            status = 'approved'
        else:
            status = 'failed'
        
        return self._build_final_result(total_score, status, execution_time)
    
    def _step1_validate_syntax(self, code: str) -> Dict[str, Any]:
        """
        PASO 1: Validación de sintaxis usando AST
        Otorga 20 puntos si la sintaxis es correcta
        """
        try:
            ast.parse(code)
            self.score_breakdown['syntax'] = 20
            self.feedback.append({
                'type': 'success',
                'message': '✅ Sintaxis correcta (+20 puntos)',
                'step': 1
            })
            
            self.detailed_results['syntax'] = {
                'valid': True,
                'score': 20
            }
            
            return {'valid': True}
            
        except SyntaxError as e:
            error_msg = f"Error de sintaxis en línea {e.lineno}: {e.msg}"
            
            self.score_breakdown['syntax'] = 0
            self.feedback.append({
                'type': 'error',
                'message': f'❌ {error_msg}',
                'step': 1
            })
            
            self.detailed_results['syntax'] = {
                'valid': False,
                'error': error_msg,
                'line': e.lineno,
                'score': 0
            }
            
            return {'valid': False, 'error': error_msg}
        
        except Exception as e:
            error_msg = f"Error inesperado al analizar código: {str(e)}"
            
            self.score_breakdown['syntax'] = 0
            self.feedback.append({
                'type': 'error',
                'message': f'❌ {error_msg}',
                'step': 1
            })
            
            self.detailed_results['syntax'] = {
                'valid': False,
                'error': error_msg,
                'score': 0
            }
            
            return {'valid': False, 'error': error_msg}
    
    def _step2_3_execute_with_tests(self, code: str, test_cases_json: str) -> Dict[str, Any]:
        """
        PASO 2-3-4: Ejecución en sandbox + Test cases + Validación outputs
        
        Distribución:
        - 30 puntos por ejecución exitosa (al menos un test pasa)
        - 40 puntos proporcionales a tests pasados
        """
        try:
            # Parsear test cases
            if isinstance(test_cases_json, str):
                test_cases = json.loads(test_cases_json)
            else:
                test_cases = test_cases_json
            
            if not test_cases or len(test_cases) == 0:
                # Sin test cases, solo ejecutar código
                result = self.sandbox.execute(code)
                
                if result['success']:
                    self.score_breakdown['execution'] = 30
                    self.score_breakdown['test_cases'] = 40  # Dar puntos completos si no hay tests
                    
                    self.feedback.append({
                        'type': 'success',
                        'message': '✅ Código ejecutado correctamente (+30 puntos)',
                        'step': 2
                    })
                    self.feedback.append({
                        'type': 'info',
                        'message': 'ℹ️  Sin test cases para validar (+40 puntos por defecto)',
                        'step': 3
                    })
                else:
                    self.feedback.append({
                        'type': 'error',
                        'message': f'❌ Error de ejecución: {result["error"]}',
                        'step': 2
                    })
                
                return {
                    'executed': result['success'],
                    'tests_passed': 0,
                    'tests_total': 0,
                    'execution_result': result
                }
            
            # Ejecutar test cases
            tests_passed = 0
            tests_total = len(test_cases)
            test_results = []
            
            for i, test in enumerate(test_cases, 1):
                test_input = test.get('input', [])
                expected_output = test.get('expected_output', '')
                description = test.get('description', f'Test {i}')
                
                # Ejecutar con el test case
                result = self.sandbox.execute_with_test(code, test_input, expected_output)
                
                test_results.append({
                    'test_number': i,
                    'description': description,
                    'passed': result.get('test_passed', False),
                    'expected': expected_output,
                    'actual': result.get('actual_output', ''),
                    'error': result.get('error', None)
                })
                
                if result.get('test_passed', False):
                    tests_passed += 1
            
            # Calcular puntos de ejecución (30 puntos si al menos 1 test pasa)
            if tests_passed > 0:
                self.score_breakdown['execution'] = 30
                self.feedback.append({
                    'type': 'success',
                    'message': '✅ Código ejecutado correctamente (+30 puntos)',
                    'step': 2
                })
            else:
                self.score_breakdown['execution'] = 0
                self.feedback.append({
                    'type': 'error',
                    'message': '❌ El código no pasó ningún test',
                    'step': 2
                })
            
            # Calcular puntos de tests (40 puntos proporcionales)
            test_score = int((tests_passed / tests_total) * 40)
            self.score_breakdown['test_cases'] = test_score
            
            if tests_passed == tests_total:
                self.feedback.append({
                    'type': 'success',
                    'message': f'✅ Todos los tests pasados: {tests_passed}/{tests_total} (+{test_score} puntos)',
                    'step': 3
                })
            elif tests_passed > 0:
                self.feedback.append({
                    'type': 'warning',
                    'message': f'⚠️  Tests pasados: {tests_passed}/{tests_total} (+{test_score} puntos)',
                    'step': 3
                })
            else:
                self.feedback.append({
                    'type': 'error',
                    'message': f'❌ No se pasaron los tests: 0/{tests_total} (0 puntos)',
                    'step': 3
                })
            
            # Guardar resultados detallados
            self.detailed_results['tests'] = {
                'passed': tests_passed,
                'total': tests_total,
                'percentage': (tests_passed / tests_total) * 100,
                'results': test_results,
                'score_execution': self.score_breakdown['execution'],
                'score_tests': self.score_breakdown['test_cases']
            }
            
            return {
                'executed': True,
                'tests_passed': tests_passed,
                'tests_total': tests_total,
                'test_results': test_results
            }
        
        except json.JSONDecodeError:
            self.feedback.append({
                'type': 'error',
                'message': '❌ Error: Test cases con formato JSON inválido',
                'step': 3
            })
            return {
                'executed': False,
                'tests_passed': 0,
                'tests_total': 0,
                'error': 'JSON inválido'
            }
        
        except Exception as e:
            self.feedback.append({
                'type': 'error',
                'message': f'❌ Error ejecutando tests: {str(e)}',
                'step': 3
            })
            return {
                'executed': False,
                'tests_passed': 0,
                'tests_total': 0,
                'error': str(e)
            }
    
    def _step5_check_best_practices(self, code: str) -> Dict[str, Any]:
        """
        PASO 5: Análisis de buenas prácticas (PEP 8)
        Otorga hasta 10 puntos
        """
        pep8_result = self.pep8_checker.check_code(code)
        
        score = pep8_result['score']
        self.score_breakdown['best_practices'] = score
        
        if score == 10:
            self.feedback.append({
                'type': 'success',
                'message': f'✅ Excelentes prácticas de código (+{score} puntos)',
                'step': 5
            })
        elif score >= 7:
            self.feedback.append({
                'type': 'success',
                'message': f'✅ Buenas prácticas de código (+{score} puntos)',
                'step': 5
            })
        elif score >= 5:
            self.feedback.append({
                'type': 'warning',
                'message': f'⚠️  Prácticas de código aceptables (+{score} puntos)',
                'step': 5
            })
        else:
            self.feedback.append({
                'type': 'warning',
                'message': f'⚠️  El código necesita mejorar sus prácticas (+{score} puntos)',
                'step': 5
            })
        
        # Agregar issues específicos
        for issue in pep8_result.get('issues', []):
            self.feedback.append({
                'type': 'info',
                'message': f'ℹ️  {issue}',
                'step': 5
            })
        
        self.detailed_results['pep8'] = pep8_result
        
        return pep8_result
    
    def _step6_generate_feedback(self, execution_result: Dict, pep8_result: Dict):
        """
        PASO 6: Retroalimentación personalizada
        Genera recomendaciones basadas en los resultados
        """
        recommendations = []
        
        # Recomendaciones según score
        total_score = sum(self.score_breakdown.values())
        
        if total_score < 60:
            recommendations.append("📚 Sigue practicando. Revisa los conceptos básicos del ejercicio.")
        elif total_score < 80:
            recommendations.append("💪 Buen trabajo. Sigue mejorando la calidad de tu código.")
        elif total_score < 95:
            recommendations.append("🌟 Muy bien. Ya dominas este tema, sigue así.")
        else:
            recommendations.append("🏆 ¡Excelente! Código de alta calidad.")
        
        # Recomendaciones específicas de PEP8
        for rec in pep8_result.get('recommendations', []):
            recommendations.append(f"💡 {rec}")
        
        # Recomendaciones de tests fallidos
        if 'tests' in self.detailed_results:
            tests_info = self.detailed_results['tests']
            if tests_info['passed'] < tests_info['total']:
                failed_tests = tests_info['total'] - tests_info['passed']
                recommendations.append(f"🔍 Revisa los {failed_tests} test(s) fallido(s) para encontrar errores.")
        
        self.detailed_results['recommendations'] = recommendations
    
    def _build_final_result(self, total_score: int, status: str, execution_time: float) -> Dict[str, Any]:
        """Construye el resultado final de la evaluación"""
        return {
            'score': total_score,
            'score_breakdown': self.score_breakdown,
            'status': status,
            'feedback': self.feedback,
            'recommendations': self.detailed_results.get('recommendations', []),
            'detailed_results': self.detailed_results,
            'execution_time': round(execution_time, 3),
            'timestamp': datetime.now().isoformat(),
            'passed': status == 'approved'
        }
    
    def evaluate_simple(self, code: str) -> Dict[str, Any]:
        """
        Evaluación simple sin test cases (solo análisis estático)
        Útil para el evaluador general
        """
        # Sin test cases, solo dar JSON vacío
        return self.evaluate_complete(code, '[]', exercise_id=None)


# Funciones helper para uso rápido
def evaluate_code(code: str, test_cases: str, exercise_id: int = None) -> Dict[str, Any]:
    """Evalúa código completo (función helper)"""
    evaluator = CodeEvaluator()
    return evaluator.evaluate_complete(code, test_cases, exercise_id)


def evaluate_code_simple(code: str) -> Dict[str, Any]:
    """Evalúa código sin test cases (función helper)"""
    evaluator = CodeEvaluator()
    return evaluator.evaluate_simple(code)