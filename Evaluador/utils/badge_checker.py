"""
Sistema de Verificación Automática de Badges
Verifica y desbloquea badges después de cada evaluación
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from typing import Dict, List, Any
from database.database_manager import DatabaseManager


class BadgeChecker:
    """
    Verificador automático de badges
    
    Los 12 badges obligatorios:
    1. Primera Evaluación (1 evaluación)
    2. Estudiante Activo (5 evaluaciones)
    3. Estudiante Dedicado (10 evaluaciones)
    4. Promedio Notable (promedio ≥ 70)
    5. Promedio Excelente (promedio ≥ 85)
    6. Puntuación Perfecta (score = 100)
    7. Creador de Funciones (3 ejercicios de funciones con score ≥ 60)
    8. Maestro de Bucles (5 ejercicios de bucles con score ≥ 60)
    9. Rey de Condicionales (5 ejercicios de condicionales con score ≥ 60)
    10. Programador POO (1 ejercicio de POO con score ≥ 60)
    11. Debugger Pro (corrigió 1 ejercicio fallido)
    12. Maestro del Código (nivel Avanzado)
    """
    
    def __init__(self):
        self.db = DatabaseManager()
        self.newly_unlocked = []
    
    def check_all_badges(self, user_id: int) -> Dict[str, Any]:
        """
        Verifica todos los badges para un usuario
        
        Args:
            user_id: ID del usuario
        
        Returns:
            Dict con badges desbloqueados y nuevos badges
        """
        self.newly_unlocked = []
        
        # Obtener datos del usuario
        user_data = self._get_user_data(user_id)
        
        if not user_data:
            return {
                'success': False,
                'error': 'Usuario no encontrado',
                'newly_unlocked': []
            }
        
        # Verificar cada badge
        self._check_badge_1_primera_evaluacion(user_id, user_data)
        self._check_badge_2_estudiante_activo(user_id, user_data)
        self._check_badge_3_estudiante_dedicado(user_id, user_data)
        self._check_badge_4_promedio_notable(user_id, user_data)
        self._check_badge_5_promedio_excelente(user_id, user_data)
        self._check_badge_6_puntuacion_perfecta(user_id, user_data)
        self._check_badge_7_creador_funciones(user_id, user_data)
        self._check_badge_8_maestro_bucles(user_id, user_data)
        self._check_badge_9_rey_condicionales(user_id, user_data)
        self._check_badge_10_programador_poo(user_id, user_data)
        self._check_badge_11_debugger_pro(user_id, user_data)
        self._check_badge_12_maestro_codigo(user_id, user_data)
        
        return {
            'success': True,
            'total_badges': len(self.db.get_user_badges(user_id)),
            'newly_unlocked': self.newly_unlocked,
            'has_new_badges': len(self.newly_unlocked) > 0
        }
    
    def _get_user_data(self, user_id: int) -> Dict[str, Any]:
        """Obtiene datos completos del usuario para verificaciones"""
        import sqlite3
        
        conn = sqlite3.connect(self.db.db_path)
        cursor = conn.cursor()
        
        # Datos básicos del usuario
        cursor.execute('SELECT average_score, level FROM users WHERE id = ?', (user_id,))
        user_info = cursor.fetchone()
        
        if not user_info:
            conn.close()
            return None
        
        average_score, level = user_info
        
        # Total de evaluaciones
        cursor.execute('SELECT COUNT(*) FROM evaluations WHERE user_id = ?', (user_id,))
        total_evaluations = cursor.fetchone()[0]
        
        # Score máximo alcanzado
        cursor.execute('SELECT MAX(score) FROM evaluations WHERE user_id = ?', (user_id,))
        max_score = cursor.fetchone()[0] or 0
        
        # Evaluaciones por topic con score >= 60
        cursor.execute('''
            SELECT ex.topic, COUNT(*) as count
            FROM evaluations ev
            JOIN exercises ex ON ev.exercise_id = ex.id
            WHERE ev.user_id = ? AND ev.score >= 60
            GROUP BY ex.topic
        ''', (user_id,))
        
        topics_completed = {}
        for row in cursor.fetchall():
            topics_completed[row[0]] = row[1]
        
        # Verificar si corrigió algún ejercicio fallido (Debugger Pro)
        cursor.execute('''
            SELECT exercise_id, COUNT(*) as attempts, MAX(score) as best_score
            FROM evaluations
            WHERE user_id = ?
            GROUP BY exercise_id
            HAVING COUNT(*) > 1 AND best_score >= 60
        ''', (user_id,))
        
        has_retry_success = cursor.fetchone() is not None
        
        conn.close()
        
        return {
            'user_id': user_id,
            'average_score': average_score or 0,
            'level': level or 'Principiante',
            'total_evaluations': total_evaluations,
            'max_score': max_score,
            'topics_completed': topics_completed,
            'has_retry_success': has_retry_success
        }
    
    def _unlock_badge(self, user_id: int, badge_id: int, badge_name: str) -> bool:
        """Intenta desbloquear un badge"""
        if not self.db.has_badge(user_id, badge_id):
            success = self.db.unlock_badge(user_id, badge_id)
            if success:
                self.newly_unlocked.append({
                    'badge_id': badge_id,
                    'badge_name': badge_name
                })
                return True
        return False
    
    # ==================== VERIFICADORES DE BADGES ====================
    
    def _check_badge_1_primera_evaluacion(self, user_id: int, data: Dict):
        """Badge 1: Primera Evaluación (1 evaluación)"""
        if data['total_evaluations'] >= 1:
            self._unlock_badge(user_id, 1, 'Primera Evaluación')
    
    def _check_badge_2_estudiante_activo(self, user_id: int, data: Dict):
        """Badge 2: Estudiante Activo (5 evaluaciones)"""
        if data['total_evaluations'] >= 5:
            self._unlock_badge(user_id, 2, 'Estudiante Activo')
    
    def _check_badge_3_estudiante_dedicado(self, user_id: int, data: Dict):
        """Badge 3: Estudiante Dedicado (10 evaluaciones)"""
        if data['total_evaluations'] >= 10:
            self._unlock_badge(user_id, 3, 'Estudiante Dedicado')
    
    def _check_badge_4_promedio_notable(self, user_id: int, data: Dict):
        """Badge 4: Promedio Notable (promedio ≥ 70)"""
        if data['average_score'] >= 70:
            self._unlock_badge(user_id, 4, 'Promedio Notable')
    
    def _check_badge_5_promedio_excelente(self, user_id: int, data: Dict):
        """Badge 5: Promedio Excelente (promedio ≥ 85)"""
        if data['average_score'] >= 85:
            self._unlock_badge(user_id, 5, 'Promedio Excelente')
    
    def _check_badge_6_puntuacion_perfecta(self, user_id: int, data: Dict):
        """Badge 6: Puntuación Perfecta (score = 100)"""
        if data['max_score'] == 100:
            self._unlock_badge(user_id, 6, 'Puntuación Perfecta')
    
    def _check_badge_7_creador_funciones(self, user_id: int, data: Dict):
        """Badge 7: Creador de Funciones (3 ejercicios de funciones con score ≥ 60)"""
        funciones_count = data['topics_completed'].get('funciones', 0)
        if funciones_count >= 3:
            self._unlock_badge(user_id, 7, 'Creador de Funciones')
    
    def _check_badge_8_maestro_bucles(self, user_id: int, data: Dict):
        """Badge 8: Maestro de Bucles (5 ejercicios de bucles con score ≥ 60)"""
        bucles_count = data['topics_completed'].get('bucles', 0)
        if bucles_count >= 5:
            self._unlock_badge(user_id, 8, 'Maestro de Bucles')
    
    def _check_badge_9_rey_condicionales(self, user_id: int, data: Dict):
        """Badge 9: Rey de Condicionales (5 ejercicios de condicionales con score ≥ 60)"""
        condicionales_count = data['topics_completed'].get('condicionales', 0)
        if condicionales_count >= 5:
            self._unlock_badge(user_id, 9, 'Rey de Condicionales')
    
    def _check_badge_10_programador_poo(self, user_id: int, data: Dict):
        """Badge 10: Programador POO (1 ejercicio de POO con score ≥ 60)"""
        poo_count = data['topics_completed'].get('poo', 0)
        if poo_count >= 1:
            self._unlock_badge(user_id, 10, 'Programador POO')
    
    def _check_badge_11_debugger_pro(self, user_id: int, data: Dict):
        """Badge 11: Debugger Pro (corrigió 1 ejercicio fallido)"""
        if data['has_retry_success']:
            self._unlock_badge(user_id, 11, 'Debugger Pro')
    
    def _check_badge_12_maestro_codigo(self, user_id: int, data: Dict):
        """Badge 12: Maestro del Código (nivel Avanzado)"""
        if data['level'] == 'Avanzado':
            self._unlock_badge(user_id, 12, 'Maestro del Código')
    
    # ==================== MÉTODOS DE CONSULTA ====================
    
    def get_badge_progress(self, user_id: int) -> Dict[str, Any]:
        """
        Obtiene el progreso del usuario hacia cada badge
        
        Returns:
            Dict con progreso de cada badge
        """
        data = self._get_user_data(user_id)
        
        if not data:
            return {'error': 'Usuario no encontrado'}
        
        user_badges = self.db.get_user_badges(user_id)
        unlocked_ids = [b['id'] for b in user_badges]
        
        progress = {
            'badges': [
                {
                    'id': 1,
                    'name': 'Primera Evaluación',
                    'unlocked': 1 in unlocked_ids,
                    'progress': min(data['total_evaluations'], 1),
                    'required': 1,
                    'percentage': min(data['total_evaluations'] / 1 * 100, 100)
                },
                {
                    'id': 2,
                    'name': 'Estudiante Activo',
                    'unlocked': 2 in unlocked_ids,
                    'progress': min(data['total_evaluations'], 5),
                    'required': 5,
                    'percentage': min(data['total_evaluations'] / 5 * 100, 100)
                },
                {
                    'id': 3,
                    'name': 'Estudiante Dedicado',
                    'unlocked': 3 in unlocked_ids,
                    'progress': min(data['total_evaluations'], 10),
                    'required': 10,
                    'percentage': min(data['total_evaluations'] / 10 * 100, 100)
                },
                {
                    'id': 4,
                    'name': 'Promedio Notable',
                    'unlocked': 4 in unlocked_ids,
                    'progress': round(data['average_score'], 1),
                    'required': 70,
                    'percentage': min(data['average_score'] / 70 * 100, 100)
                },
                {
                    'id': 5,
                    'name': 'Promedio Excelente',
                    'unlocked': 5 in unlocked_ids,
                    'progress': round(data['average_score'], 1),
                    'required': 85,
                    'percentage': min(data['average_score'] / 85 * 100, 100)
                },
                {
                    'id': 6,
                    'name': 'Puntuación Perfecta',
                    'unlocked': 6 in unlocked_ids,
                    'progress': data['max_score'],
                    'required': 100,
                    'percentage': data['max_score']
                },
                {
                    'id': 7,
                    'name': 'Creador de Funciones',
                    'unlocked': 7 in unlocked_ids,
                    'progress': data['topics_completed'].get('funciones', 0),
                    'required': 3,
                    'percentage': min(data['topics_completed'].get('funciones', 0) / 3 * 100, 100)
                },
                {
                    'id': 8,
                    'name': 'Maestro de Bucles',
                    'unlocked': 8 in unlocked_ids,
                    'progress': data['topics_completed'].get('bucles', 0),
                    'required': 5,
                    'percentage': min(data['topics_completed'].get('bucles', 0) / 5 * 100, 100)
                },
                {
                    'id': 9,
                    'name': 'Rey de Condicionales',
                    'unlocked': 9 in unlocked_ids,
                    'progress': data['topics_completed'].get('condicionales', 0),
                    'required': 5,
                    'percentage': min(data['topics_completed'].get('condicionales', 0) / 5 * 100, 100)
                },
                {
                    'id': 10,
                    'name': 'Programador POO',
                    'unlocked': 10 in unlocked_ids,
                    'progress': data['topics_completed'].get('poo', 0),
                    'required': 1,
                    'percentage': min(data['topics_completed'].get('poo', 0) / 1 * 100, 100)
                },
                {
                    'id': 11,
                    'name': 'Debugger Pro',
                    'unlocked': 11 in unlocked_ids,
                    'progress': 1 if data['has_retry_success'] else 0,
                    'required': 1,
                    'percentage': 100 if data['has_retry_success'] else 0
                },
                {
                    'id': 12,
                    'name': 'Maestro del Código',
                    'unlocked': 12 in unlocked_ids,
                    'progress': data['level'],
                    'required': 'Avanzado',
                    'percentage': 100 if data['level'] == 'Avanzado' else (50 if data['level'] == 'Intermedio' else 0)
                }
            ],
            'total_unlocked': len(unlocked_ids),
            'total_badges': 12
        }
        
        return progress
    
    def get_next_badges_to_unlock(self, user_id: int, limit: int = 3) -> List[Dict]:
        """
        Obtiene los próximos badges más cercanos a desbloquear
        
        Args:
            user_id: ID del usuario
            limit: Cantidad máxima de badges a retornar
        
        Returns:
            Lista de badges ordenados por cercanía a desbloquearse
        """
        progress = self.get_badge_progress(user_id)
        
        if 'error' in progress:
            return []
        
        # Filtrar solo badges no desbloqueados
        locked_badges = [b for b in progress['badges'] if not b['unlocked']]
        
        # Ordenar por porcentaje de progreso (descendente)
        locked_badges.sort(key=lambda x: x['percentage'], reverse=True)
        
        return locked_badges[:limit]


# ==================== FUNCIONES HELPER ====================

def check_badges_after_evaluation(user_id: int) -> Dict[str, Any]:
    """
    Verifica badges después de una evaluación (función helper)
    
    Args:
        user_id: ID del usuario
    
    Returns:
        Dict con resultado de verificación
    """
    checker = BadgeChecker()
    return checker.check_all_badges(user_id)


def get_user_badge_progress(user_id: int) -> Dict[str, Any]:
    """
    Obtiene progreso de badges de un usuario (función helper)
    
    Args:
        user_id: ID del usuario
    
    Returns:
        Dict con progreso detallado
    """
    checker = BadgeChecker()
    return checker.get_badge_progress(user_id)


def get_next_badges(user_id: int, limit: int = 3) -> List[Dict]:
    """
    Obtiene próximos badges a desbloquear (función helper)
    
    Args:
        user_id: ID del usuario
        limit: Cantidad de badges a retornar
    
    Returns:
        Lista de badges cercanos a desbloquearse
    """
    checker = BadgeChecker()
    return checker.get_next_badges_to_unlock(user_id, limit)