from database_new import DatabaseManager

def seed_badges():
    """Insertar los 12 badges obligatorios"""
    db = DatabaseManager()
    
    badges_data = [
        # Badge 1
        ('Primera Evaluación', 'Completaste tu primera evaluación', '🎯', 'evaluation_count', '1'),
        
        # Badge 2
        ('Estudiante Activo', 'Completaste 5 evaluaciones', '📚', 'evaluation_count', '5'),
        
        # Badge 3
        ('Estudiante Dedicado', 'Completaste 10 evaluaciones', '🔥', 'evaluation_count', '10'),
        
        # Badge 4
        ('Promedio Notable', 'Alcanzaste un promedio de 70 o más', '⭐', 'average_score', '70'),
        
        # Badge 5
        ('Promedio Excelente', 'Alcanzaste un promedio de 85 o más', '🏆', 'average_score', '85'),
        
        # Badge 6
        ('Puntuación Perfecta', 'Obtuviste un score de 100', '💯', 'perfect_score', '100'),
        
        # Badge 7
        ('Creador de Funciones', 'Completaste 3 ejercicios de funciones', '⚙️', 'topic_count', 'funciones:3'),
        
        # Badge 8
        ('Maestro de Bucles', 'Completaste 5 ejercicios de bucles', '🔁', 'topic_count', 'bucles:5'),
        
        # Badge 9
        ('Rey de Condicionales', 'Completaste 5 ejercicios de condicionales', '🔀', 'topic_count', 'condicionales:5'),
        
        # Badge 10
        ('Programador POO', 'Completaste 1 ejercicio de POO', '🏗️', 'topic_count', 'poo:1'),
        
        # Badge 11
        ('Debugger Pro', 'Corregiste un ejercicio fallido', '🐛', 'retry_success', '1'),
        
        # Badge 12
        ('Maestro del Código', 'Alcanzaste nivel Avanzado', '👑', 'level', 'Avanzado')
    ]
    
    for badge in badges_data:
        badge_id = db.create_badge(*badge)
        if badge_id:
            print(f"✅ Badge creado: {badge[0]} (ID: {badge_id})")
        else:
            print(f"⚠️  Badge ya existe: {badge[0]}")
    
    print("\n✅ Seed de badges completado")

if __name__ == '__main__':
    seed_badges()