import sqlite3
from datetime import datetime
import json
import bcrypt

class DatabaseManager:
    def __init__(self, db_path='./evaluador.db'):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Crear las 5 tablas obligatorias"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # TABLA 1: USERS (users: id, name, email, password_hash, type, created_at)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                type TEXT NOT NULL CHECK(type IN ('student', 'teacher')),
                created_at TEXT NOT NULL,
                level TEXT DEFAULT 'Principiante',
                average_score REAL DEFAULT 0
            )
        ''')
        
        # TABLA 2: EXERCISES (id, title, description, difficulty, template_code, test_cases, topic)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS exercises (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                difficulty TEXT NOT NULL CHECK(difficulty IN ('Fácil', 'Medio', 'Difícil')),
                template_code TEXT NOT NULL,
                test_cases TEXT NOT NULL,
                topic TEXT NOT NULL
            )
        ''')
        
        # TABLA 3: EVALUATIONS (id, user_id, exercise_id, code, score, feedback, status, execution_time)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS evaluations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                exercise_id INTEGER NOT NULL,
                code TEXT NOT NULL,
                score INTEGER NOT NULL CHECK(score >= 0 AND score <= 100),
                feedback TEXT,
                status TEXT NOT NULL CHECK(status IN ('approved', 'failed', 'error')),
                execution_time REAL,
                score_breakdown TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (exercise_id) REFERENCES exercises(id)
            )
        ''')
        
        # TABLA 4: BADGES (id, name, description, icon, condition_type, condition_value)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS badges (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                description TEXT NOT NULL,
                icon TEXT NOT NULL,
                condition_type TEXT NOT NULL,
                condition_value TEXT NOT NULL
            )
        ''')
        
        # TABLA 5: USER_BADGES (id, user_id, badge_id, unlocked_at)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_badges (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                badge_id INTEGER NOT NULL,
                unlocked_at TEXT NOT NULL,
                UNIQUE(user_id, badge_id),
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (badge_id) REFERENCES badges(id)
            )
        ''')
        
        conn.commit()
        conn.close()
        print("✅ Base de datos inicializada con 5 tablas obligatorias")
    
    # ==================== USERS ====================
    
    def create_user(self, name, email, password, user_type='student'):
        """Registrar nuevo usuario con bcrypt"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Hash password con bcrypt
            password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt(rounds=12))
            
            cursor.execute('''
                INSERT INTO users (name, email, password_hash, type, created_at)
                VALUES (?, ?, ?, ?, ?)
            ''', (name, email, password_hash, user_type, datetime.now().isoformat()))
            
            user_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            return {'success': True, 'user_id': user_id, 'name': name}
        
        except sqlite3.IntegrityError:
            return {'success': False, 'error': 'Email ya registrado'}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def authenticate_user(self, email, password):
        """Login con verificación bcrypt"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('SELECT id, name, password_hash, type FROM users WHERE email = ?', (email,))
            user = cursor.fetchone()
            conn.close()
            
            if not user:
                return {'success': False, 'error': 'Usuario no encontrado'}
            
            user_id, name, password_hash, user_type = user
            
            # Verificar password
            if bcrypt.checkpw(password.encode('utf-8'), password_hash):
                return {
                    'success': True,
                    'user_id': user_id,
                    'name': name,
                    'type': user_type
                }
            else:
                return {'success': False, 'error': 'Contraseña incorrecta'}
        
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def get_user(self, user_id):
        """Obtener info de usuario"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, name, email, type, level, average_score, created_at
            FROM users WHERE id = ?
        ''', (user_id,))
        
        user = cursor.fetchone()
        conn.close()
        
        if user:
            return {
                'id': user[0],
                'name': user[1],
                'email': user[2],
                'type': user[3],
                'level': user[4],
                'average_score': user[5],
                'created_at': user[6]
            }
        return None
    
    def update_user_stats(self, user_id):
        """Actualizar nivel y promedio del usuario"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Calcular promedio
        cursor.execute('''
            SELECT AVG(score) FROM evaluations WHERE user_id = ?
        ''', (user_id,))
        
        avg = cursor.fetchone()[0] or 0
        
        # Determinar nivel
        if avg < 60:
            level = 'Principiante'
        elif avg < 85:
            level = 'Intermedio'
        else:
            level = 'Avanzado'
        
        # Actualizar
        cursor.execute('''
            UPDATE users SET average_score = ?, level = ?
            WHERE id = ?
        ''', (round(avg, 2), level, user_id))
        
        conn.commit()
        conn.close()
        
        return {'level': level, 'average': round(avg, 2)}
    
    # ==================== EXERCISES ====================
    
    def create_exercise(self, title, description, difficulty, template_code, test_cases, topic):
        """Crear nuevo ejercicio"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # test_cases debe ser JSON string
        if isinstance(test_cases, list):
            test_cases = json.dumps(test_cases)
        
        cursor.execute('''
            INSERT INTO exercises (title, description, difficulty, template_code, test_cases, topic)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (title, description, difficulty, template_code, test_cases, topic))
        
        exercise_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return exercise_id
    
    def get_exercise(self, exercise_id):
        """Obtener ejercicio por ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM exercises WHERE id = ?', (exercise_id,))
        exercise = cursor.fetchone()
        conn.close()
        
        if exercise:
            return {
                'id': exercise[0],
                'title': exercise[1],
                'description': exercise[2],
                'difficulty': exercise[3],
                'template_code': exercise[4],
                'test_cases': exercise[5],
                'topic': exercise[6]
            }
        return None
    
    def get_exercises_by_difficulty(self, difficulty):
        """Obtener ejercicios por dificultad"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM exercises WHERE difficulty = ?', (difficulty,))
        exercises = cursor.fetchall()
        conn.close()
        
        return [
            {
                'id': ex[0],
                'title': ex[1],
                'description': ex[2],
                'difficulty': ex[3],
                'topic': ex[6]
            } for ex in exercises
        ]
    
    def get_all_exercises(self):
        """Obtener todos los ejercicios"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM exercises ORDER BY difficulty, topic')
        exercises = cursor.fetchall()
        conn.close()
        
        return [
            {
                'id': ex[0],
                'title': ex[1],
                'description': ex[2],
                'difficulty': ex[3],
                'template_code': ex[4],
                'topic': ex[6]
            } for ex in exercises
        ]
    
    # ==================== EVALUATIONS ====================
    
    def save_evaluation(self, user_id, exercise_id, code, score, feedback, status, execution_time, score_breakdown):
        """Guardar evaluación"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO evaluations 
            (user_id, exercise_id, code, score, feedback, status, execution_time, score_breakdown, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, exercise_id, code, score, feedback, status, execution_time, 
              json.dumps(score_breakdown), datetime.now().isoformat()))
        
        eval_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        # Actualizar stats del usuario
        self.update_user_stats(user_id)
        
        return eval_id
    
    def get_user_evaluations(self, user_id):
        """Obtener todas las evaluaciones de un usuario"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT e.id, e.score, e.status, e.created_at, ex.title, ex.topic
            FROM evaluations e
            JOIN exercises ex ON e.exercise_id = ex.id
            WHERE e.user_id = ?
            ORDER BY e.created_at DESC
        ''', (user_id,))
        
        evaluations = cursor.fetchall()
        conn.close()
        
        return [
            {
                'id': ev[0],
                'score': ev[1],
                'status': ev[2],
                'date': ev[3],
                'exercise_title': ev[4],
                'topic': ev[5]
            } for ev in evaluations
        ]
    
    def get_evaluation_details(self, evaluation_id):
        """Obtener detalles completos de una evaluación"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT e.*, ex.title, ex.topic
            FROM evaluations e
            JOIN exercises ex ON e.exercise_id = ex.id
            WHERE e.id = ?
        ''', (evaluation_id,))
        
        eval_data = cursor.fetchone()
        conn.close()
        
        if eval_data:
            return {
                'id': eval_data[0],
                'user_id': eval_data[1],
                'exercise_id': eval_data[2],
                'code': eval_data[3],
                'score': eval_data[4],
                'feedback': eval_data[5],
                'status': eval_data[6],
                'execution_time': eval_data[7],
                'score_breakdown': json.loads(eval_data[8]) if eval_data[8] else {},
                'created_at': eval_data[9],
                'exercise_title': eval_data[10],
                'topic': eval_data[11]
            }
        return None
    
    # ==================== BADGES ====================
    
    def create_badge(self, name, description, icon, condition_type, condition_value):
        """Crear badge"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO badges (name, description, icon, condition_type, condition_value)
                VALUES (?, ?, ?, ?, ?)
            ''', (name, description, icon, condition_type, condition_value))
            
            badge_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            return badge_id
        except sqlite3.IntegrityError:
            conn.close()
            return None
    
    def get_all_badges(self):
        """Obtener todos los badges"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM badges')
        badges = cursor.fetchall()
        conn.close()
        
        return [
            {
                'id': b[0],
                'name': b[1],
                'description': b[2],
                'icon': b[3],
                'condition_type': b[4],
                'condition_value': b[5]
            } for b in badges
        ]
    
    def unlock_badge(self, user_id, badge_id):
        """Desbloquear badge para usuario"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO user_badges (user_id, badge_id, unlocked_at)
                VALUES (?, ?, ?)
            ''', (user_id, badge_id, datetime.now().isoformat()))
            
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            conn.close()
            return False
    
    def get_user_badges(self, user_id):
        """Obtener badges de un usuario"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT b.*, ub.unlocked_at
            FROM badges b
            JOIN user_badges ub ON b.id = ub.badge_id
            WHERE ub.user_id = ?
            ORDER BY ub.unlocked_at DESC
        ''', (user_id,))
        
        badges = cursor.fetchall()
        conn.close()
        
        return [
            {
                'id': b[0],
                'name': b[1],
                'description': b[2],
                'icon': b[3],
                'unlocked_at': b[6]
            } for b in badges
        ]
    
    def has_badge(self, user_id, badge_id):
        """Verificar si usuario tiene badge"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT COUNT(*) FROM user_badges
            WHERE user_id = ? AND badge_id = ?
        ''', (user_id, badge_id))
        
        count = cursor.fetchone()[0]
        conn.close()
        
        return count > 0