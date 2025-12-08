from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
from flask_cors import CORS
from functools import wraps
from datetime import datetime
import json
import os
import traceback  # ← IMPORTANTE

# Imports del sistema
from database import DatabaseManager
from utils import CodeEvaluator, BadgeChecker, evaluate_code, check_badges_after_evaluation
from config import config

# Inicializar Flask con carpetas correctas
app = Flask(__name__, 
            template_folder='views/templates',
            static_folder='static')

app.config.from_object(config['development'])
CORS(app)

# Inicializar base de datos
db = DatabaseManager()

# ==================== DECORADORES ====================

def login_required(f):
    """Decorator para rutas que requieren autenticación"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            if request.is_json or request.path.startswith('/api/'):
                return jsonify({'error': 'No autenticado'}), 401
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def teacher_required(f):
    """Decorator para rutas que requieren ser profesor"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'No autenticado'}), 401
        if session.get('user_type') != 'teacher':
            return jsonify({'error': 'Acceso denegado - Solo profesores'}), 403
        return f(*args, **kwargs)
    return decorated_function

# ==================== RUTAS DE AUTENTICACIÓN ====================

@app.route('/')
def index():
    """Página principal"""
    if 'user_id' in session:
        if session.get('user_type') == 'teacher':
            return redirect(url_for('teacher_dashboard'))
        else:
            return redirect(url_for('student_dashboard'))
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login de usuario"""
    try:
        if request.method == 'GET':
            return render_template('auth/login.html')
        
        # Log para debugging
        print(f"\n{'='*50}")
        print(f"🔐 LOGIN ATTEMPT")
        print(f"{'='*50}")
        print(f"Method: {request.method}")
        print(f"Content-Type: {request.content_type}")
        print(f"Is JSON: {request.is_json}")
        
        # Obtener datos
        if request.is_json:
            data = request.get_json()
            print(f"JSON Data: {data}")
        else:
            data = request.form
            print(f"Form Data: {dict(data)}")
        
        email = data.get('email')
        password = data.get('password')
        
        print(f"Email: {email}")
        print(f"Password: {'*' * len(password) if password else 'None'}")
        
        if not email or not password:
            error_msg = 'Email y contraseña son requeridos'
            print(f"❌ Validation Error: {error_msg}")
            
            if request.is_json:
                return jsonify({'success': False, 'error': error_msg}), 400
            flash(error_msg, 'error')
            return redirect(url_for('login'))
        
        # Autenticar usuario
        print(f"🔍 Authenticating user: {email}")
        result = db.authenticate_user(email, password)
        print(f"Authentication result: {result}")
        
        if result['success']:
            # Guardar en sesión
            session['user_id'] = result['user_id']
            session['user_name'] = result['name']
            session['user_type'] = result['type']
            
            print(f"✅ Session created:")
            print(f"   user_id: {session.get('user_id')}")
            print(f"   user_name: {session.get('user_name')}")
            print(f"   user_type: {session.get('user_type')}")
            
            # Determinar redirect
            if result['type'] == 'teacher':
                redirect_url = url_for('teacher_dashboard')
            else:
                redirect_url = url_for('student_dashboard')
            
            print(f"🔀 Redirecting to: {redirect_url}")
            
            if request.is_json:
                return jsonify({
                    'success': True,
                    'message': 'Login exitoso',
                    'redirect': redirect_url,
                    'user': {
                        'id': result['user_id'],
                        'name': result['name'],
                        'type': result['type']
                    }
                })
            else:
                return redirect(redirect_url)
        else:
            print(f"❌ Authentication failed: {result.get('error')}")
            
            if request.is_json:
                return jsonify({'success': False, 'error': result['error']}), 401
            flash(result['error'], 'error')
            return redirect(url_for('login'))
    
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        
        print(f"\n{'='*50}")
        print(f"💥 EXCEPTION IN LOGIN")
        print(f"{'='*50}")
        print(error_trace)
        print(f"{'='*50}\n")
        
        if request.is_json or request.method == 'POST':
            return jsonify({
                'success': False,
                'error': f'Error interno: {str(e)}'
            }), 500
        else:
            flash(f'Error interno: {str(e)}', 'error')
            return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Registro de nuevo usuario"""
    if request.method == 'GET':
        return render_template('auth/register.html')
    
    data = request.get_json() if request.is_json else request.form
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    user_type = data.get('type', 'student')
    
    if not all([name, email, password]):
        return jsonify({'success': False, 'error': 'Todos los campos son requeridos'}), 400
    
    # Crear usuario
    result = db.create_user(name, email, password, user_type)
    
    if result['success']:
        # Auto-login
        session['user_id'] = result['user_id']
        session['user_name'] = result['name']
        session['user_type'] = user_type
        
        if user_type == 'teacher':
            redirect_url = url_for('teacher_dashboard')
        else:
            redirect_url = url_for('student_dashboard')
        
        return jsonify({
            'success': True,
            'message': 'Registro exitoso',
            'redirect': redirect_url
        })
    else:
        return jsonify({'success': False, 'error': result['error']}), 400

@app.route('/logout')
def logout():
    """Cerrar sesión"""
    session.clear()
    return redirect(url_for('index'))

# ==================== DASHBOARD ESTUDIANTE ====================

@app.route('/student/dashboard')
@login_required
def student_dashboard():
    """Dashboard del estudiante"""
    user_id = session.get('user_id')
    
    # Obtener datos del usuario
    user = db.get_user(user_id)
    
    # Obtener evaluaciones recientes
    evaluations = db.get_user_evaluations(user_id)
    
    # Obtener badges
    badges = db.get_user_badges(user_id)
    
    # Obtener progreso de badges
    badge_checker = BadgeChecker()
    badge_progress = badge_checker.get_badge_progress(user_id)
    
    # Próximos badges
    next_badges = badge_checker.get_next_badges_to_unlock(user_id, limit=3)
    
    return render_template('student/dashboard.html',
                         user=user,
                         evaluations=evaluations[:5],  # Últimas 5
                         badges=badges,
                         badge_progress=badge_progress,
                         next_badges=next_badges)

@app.route('/student/exercises')
@login_required
def student_exercises():
    """Lista de ejercicios"""
    # Obtener ejercicios organizados por tema
    import sqlite3
    conn = sqlite3.connect(db.db_path)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT topic, COUNT(*) as count
        FROM exercises
        GROUP BY topic
    ''')
    
    topics_data = {}
    for topic, count in cursor.fetchall():
        cursor.execute('''
            SELECT id, title, description, difficulty
            FROM exercises
            WHERE topic = ?
            ORDER BY difficulty, id
        ''', (topic,))
        
        exercises = []
        for row in cursor.fetchall():
            exercises.append({
                'id': row[0],
                'title': row[1],
                'description': row[2],
                'difficulty': row[3]
            })
        
        topics_data[topic] = {
            'count': count,
            'exercises': exercises
        }
    
    conn.close()
    
    return render_template('student/exercises.html', topics=topics_data)

@app.route('/student/exercise/<int:exercise_id>')
@login_required
def solve_exercise(exercise_id):
    """Resolver un ejercicio específico"""
    exercise = db.get_exercise(exercise_id)
    
    if not exercise:
        flash('Ejercicio no encontrado', 'error')
        return redirect(url_for('student_exercises'))
    
    # Obtener evaluaciones previas del usuario en este ejercicio
    user_id = session.get('user_id')
    import sqlite3
    conn = sqlite3.connect(db.db_path)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT score, status, created_at
        FROM evaluations
        WHERE user_id = ? AND exercise_id = ?
        ORDER BY created_at DESC
        LIMIT 5
    ''', (user_id, exercise_id))
    
    previous_attempts = []
    for row in cursor.fetchall():
        previous_attempts.append({
            'score': row[0],
            'status': row[1],
            'date': row[2]
        })
    
    conn.close()
    
    return render_template('student/solve_exercise.html',
                         exercise=exercise,
                         previous_attempts=previous_attempts)

@app.route('/student/profile')
@login_required
def student_profile():
    """Perfil del estudiante"""
    user_id = session.get('user_id')
    user = db.get_user(user_id)
    
    # Estadísticas
    import sqlite3
    conn = sqlite3.connect(db.db_path)
    cursor = conn.cursor()
    
    # Total de evaluaciones
    cursor.execute('SELECT COUNT(*) FROM evaluations WHERE user_id = ?', (user_id,))
    total_evaluations = cursor.fetchone()[0]
    
    # Evaluaciones aprobadas
    cursor.execute('SELECT COUNT(*) FROM evaluations WHERE user_id = ? AND status = "approved"', (user_id,))
    approved_evaluations = cursor.fetchone()[0]
    
    # Score más alto
    cursor.execute('SELECT MAX(score) FROM evaluations WHERE user_id = ?', (user_id,))
    max_score = cursor.fetchone()[0] or 0
    
    # Ejercicios únicos completados
    cursor.execute('SELECT COUNT(DISTINCT exercise_id) FROM evaluations WHERE user_id = ? AND status = "approved"', (user_id,))
    exercises_completed = cursor.fetchone()[0]
    
    # Progreso por tema
    cursor.execute('''
        SELECT ex.topic, COUNT(*) as completed
        FROM evaluations ev
        JOIN exercises ex ON ev.exercise_id = ex.id
        WHERE ev.user_id = ? AND ev.status = 'approved'
        GROUP BY ex.topic
    ''', (user_id,))
    
    topic_progress = {}
    for topic, completed in cursor.fetchall():
        cursor.execute('SELECT COUNT(*) FROM exercises WHERE topic = ?', (topic,))
        total = cursor.fetchone()[0]
        topic_progress[topic] = {
            'completed': completed,
            'total': total,
            'percentage': (completed / total * 100) if total > 0 else 0
        }
    
    conn.close()
    
    # Badges
    badges = db.get_user_badges(user_id)
    
    stats = {
        'total_evaluations': total_evaluations,
        'approved_evaluations': approved_evaluations,
        'max_score': max_score,
        'exercises_completed': exercises_completed,
        'topic_progress': topic_progress
    }
    
    return render_template('student/profile.html',
                         user=user,
                         stats=stats,
                         badges=badges)

# ==================== DASHBOARD PROFESOR ====================

@app.route('/teacher/dashboard')
@login_required
@teacher_required
def teacher_dashboard():
    """Dashboard del profesor"""
    import sqlite3
    conn = sqlite3.connect(db.db_path)
    cursor = conn.cursor()
    
    # Estadísticas generales
    cursor.execute('SELECT COUNT(*) FROM users WHERE type = "student"')
    total_students = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM evaluations')
    total_evaluations = cursor.fetchone()[0]
    
    cursor.execute('SELECT AVG(score) FROM evaluations')
    avg_score = cursor.fetchone()[0] or 0
    
    # Estudiantes más activos
    cursor.execute('''
        SELECT u.id, u.name, u.email, COUNT(*) as evaluation_count, AVG(ev.score) as avg_score
        FROM users u
        JOIN evaluations ev ON u.id = ev.user_id
        WHERE u.type = 'student'
        GROUP BY u.id
        ORDER BY evaluation_count DESC
        LIMIT 10
    ''')
    
    top_students = []
    for row in cursor.fetchall():
        top_students.append({
            'id': row[0],
            'name': row[1],
            'email': row[2],
            'evaluations': row[3],
            'average': round(row[4], 1)
        })
    
    # Ejercicios más difíciles
    cursor.execute('''
        SELECT ex.id, ex.title, ex.difficulty, COUNT(*) as attempts, AVG(ev.score) as avg_score
        FROM exercises ex
        LEFT JOIN evaluations ev ON ex.id = ev.exercise_id
        GROUP BY ex.id
        ORDER BY avg_score ASC
        LIMIT 10
    ''')
    
    difficult_exercises = []
    for row in cursor.fetchall():
        difficult_exercises.append({
            'id': row[0],
            'title': row[1],
            'difficulty': row[2],
            'attempts': row[3] or 0,
            'average': round(row[4], 1) if row[4] else 0
        })
    
    conn.close()
    
    stats = {
        'total_students': total_students,
        'total_evaluations': total_evaluations,
        'average_score': round(avg_score, 1)
    }
    
    return render_template('teacher/dashboard.html',
                         stats=stats,
                         top_students=top_students,
                         difficult_exercises=difficult_exercises)

@app.route('/teacher/students')
@login_required
@teacher_required
def teacher_students():
    """Lista de estudiantes"""
    import sqlite3
    conn = sqlite3.connect(db.db_path)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT u.id, u.name, u.email, u.level, u.average_score, u.created_at,
               COUNT(ev.id) as evaluation_count
        FROM users u
        LEFT JOIN evaluations ev ON u.id = ev.user_id
        WHERE u.type = 'student'
        GROUP BY u.id
        ORDER BY u.name
    ''')
    
    students = []
    for row in cursor.fetchall():
        students.append({
            'id': row[0],
            'name': row[1],
            'email': row[2],
            'level': row[3],
            'average': round(row[4], 1) if row[4] else 0,
            'registered': row[5],
            'evaluations': row[6]
        })
    
    conn.close()
    
    return render_template('teacher/students_list.html', students=students)

@app.route('/teacher/student/<int:student_id>')
@login_required
@teacher_required
def teacher_student_detail(student_id):
    """Detalle de un estudiante"""
    student = db.get_user(student_id)
    
    if not student or student['type'] != 'student':
        flash('Estudiante no encontrado', 'error')
        return redirect(url_for('teacher_students'))
    
    # Evaluaciones del estudiante
    evaluations = db.get_user_evaluations(student_id)
    
    # Badges
    badges = db.get_user_badges(student_id)
    
    # Progreso de badges
    badge_checker = BadgeChecker()
    badge_progress = badge_checker.get_badge_progress(student_id)
    
    return render_template('teacher/student_detail.html',
                         student=student,
                         evaluations=evaluations,
                         badges=badges,
                         badge_progress=badge_progress)

# ==================== API DE EVALUACIÓN ====================

@app.route('/api/evaluate', methods=['POST'])
@login_required
def api_evaluate():
    """
    Evalúa código Python
    
    POST /api/evaluate
    {
        "code": "print('hello')",
        "exercise_id": 1
    }
    """
    data = request.get_json()
    code = data.get('code', '')
    exercise_id = data.get('exercise_id')
    
    if not code:
        return jsonify({'success': False, 'error': 'Código vacío'}), 400
    
    if not exercise_id:
        return jsonify({'success': False, 'error': 'Exercise ID requerido'}), 400
    
    # Obtener ejercicio
    exercise = db.get_exercise(exercise_id)
    
    if not exercise:
        return jsonify({'success': False, 'error': 'Ejercicio no encontrado'}), 404
    
    # Evaluar código
    try:
        result = evaluate_code(code, exercise['test_cases'], exercise_id)
        
        # Guardar evaluación
        user_id = session.get('user_id')
        eval_id = db.save_evaluation(
            user_id=user_id,
            exercise_id=exercise_id,
            code=code,
            score=result['score'],
            feedback=json.dumps(result['feedback']),
            status=result['status'],
            execution_time=result['execution_time'],
            score_breakdown=result['score_breakdown']
        )
        
        # Verificar badges
        badges_result = check_badges_after_evaluation(user_id)
        
        # Agregar información de badges al resultado
        result['evaluation_id'] = eval_id
        result['badges'] = {
            'newly_unlocked': badges_result['newly_unlocked'],
            'has_new_badges': badges_result['has_new_badges']
        }
        
        # Actualizar información del usuario
        user = db.get_user(user_id)
        result['user_stats'] = {
            'level': user['level'],
            'average_score': user['average_score']
        }
        
        return jsonify({
            'success': True,
            'result': result
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Error al evaluar: {str(e)}'
        }), 500

@app.route('/api/evaluate/simple', methods=['POST'])
@login_required
def api_evaluate_simple():
    """
    Evaluación simple sin test cases (para el evaluador general)
    
    POST /api/evaluate/simple
    {
        "code": "print('hello')"
    }
    """
    data = request.get_json()
    code = data.get('code', '')
    
    if not code:
        return jsonify({'success': False, 'error': 'Código vacío'}), 400
    
    try:
        evaluator = CodeEvaluator()
        result = evaluator.evaluate_simple(code)
        
        return jsonify({
            'success': True,
            'result': result
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Error al evaluar: {str(e)}'
        }), 500

# ==================== API DE EJERCICIOS ====================

@app.route('/api/exercises', methods=['GET'])
@login_required
def api_get_exercises():
    """
    Obtiene lista de ejercicios
    
    GET /api/exercises?difficulty=Fácil&topic=variables
    """
    difficulty = request.args.get('difficulty')
    topic = request.args.get('topic')
    
    import sqlite3
    conn = sqlite3.connect(db.db_path)
    cursor = conn.cursor()
    
    query = 'SELECT id, title, description, difficulty, topic FROM exercises WHERE 1=1'
    params = []
    
    if difficulty:
        query += ' AND difficulty = ?'
        params.append(difficulty)
    
    if topic:
        query += ' AND topic = ?'
        params.append(topic)
    
    query += ' ORDER BY difficulty, topic, id'
    
    cursor.execute(query, params)
    
    exercises = []
    for row in cursor.fetchall():
        exercises.append({
            'id': row[0],
            'title': row[1],
            'description': row[2],
            'difficulty': row[3],
            'topic': row[4]
        })
    
    conn.close()
    
    return jsonify({
        'success': True,
        'exercises': exercises,
        'count': len(exercises)
    })

@app.route('/api/exercise/<int:exercise_id>', methods=['GET'])
@login_required
def api_get_exercise(exercise_id):
    """Obtiene un ejercicio específico"""
    exercise = db.get_exercise(exercise_id)
    
    if not exercise:
        return jsonify({'success': False, 'error': 'Ejercicio no encontrado'}), 404
    
    return jsonify({
        'success': True,
        'exercise': exercise
    })

# ==================== API DE BADGES ====================

@app.route('/api/badges/progress', methods=['GET'])
@login_required
def api_badges_progress():
    """Obtiene progreso de badges del usuario"""
    user_id = session.get('user_id')
    
    badge_checker = BadgeChecker()
    progress = badge_checker.get_badge_progress(user_id)
    
    return jsonify({
        'success': True,
        'progress': progress
    })

@app.route('/api/badges/next', methods=['GET'])
@login_required
def api_badges_next():
    """Obtiene próximos badges a desbloquear"""
    user_id = session.get('user_id')
    limit = int(request.args.get('limit', 3))
    
    badge_checker = BadgeChecker()
    next_badges = badge_checker.get_next_badges_to_unlock(user_id, limit)
    
    return jsonify({
        'success': True,
        'badges': next_badges
    })

# ==================== API DE ESTADÍSTICAS ====================

@app.route('/api/stats/user', methods=['GET'])
@login_required
def api_user_stats():
    """Obtiene estadísticas del usuario"""
    user_id = session.get('user_id')
    user = db.get_user(user_id)
    
    import sqlite3
    conn = sqlite3.connect(db.db_path)
    cursor = conn.cursor()
    
    # Estadísticas
    cursor.execute('SELECT COUNT(*) FROM evaluations WHERE user_id = ?', (user_id,))
    total_evaluations = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM evaluations WHERE user_id = ? AND status = "approved"', (user_id,))
    approved = cursor.fetchone()[0]
    
    cursor.execute('SELECT MAX(score) FROM evaluations WHERE user_id = ?', (user_id,))
    max_score = cursor.fetchone()[0] or 0
    
    conn.close()
    
    return jsonify({
        'success': True,
        'stats': {
            'name': user['name'],
            'level': user['level'],
            'average_score': user['average_score'],
            'total_evaluations': total_evaluations,
            'approved_evaluations': approved,
            'max_score': max_score
        }
    })

# ==================== MANEJO DE ERRORES ====================

@app.errorhandler(404)
def not_found(error):
    if request.path.startswith('/api/'):
        return jsonify({'error': 'Endpoint no encontrado'}), 404
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    if request.path.startswith('/api/'):
        return jsonify({'error': 'Error interno del servidor'}), 500
    return render_template('500.html'), 500

# ==================== EJECUTAR APLICACIÓN ====================

if __name__ == '__main__':
    print("=" * 70)
    print("🚀 SISTEMA DE EVALUACIÓN AUTOMÁTICA DE CÓDIGO PYTHON")
    print("=" * 70)
    print(f"📡 Servidor: http://localhost:5000")
    print(f"📊 Base de datos: {db.db_path}")
    print()
    print("👨‍🏫 Profesor: admin@evaluador.com / admin123")
    print("👨‍🎓 Estudiante: estudiante@test.com / test123")
    print()
    print("✅ Sistema iniciado correctamente")
    print("=" * 70)
    print()
    
    app.run(debug=True, host='0.0.0.0', port=5000)