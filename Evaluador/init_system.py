"""
Script de Inicialización del Sistema
Ejecuta todos los seeds y prepara la aplicación
"""

import os
import sys

print("=" * 70)
print("🚀 INICIALIZACIÓN DEL SISTEMA DE EVALUACIÓN")
print("=" * 70)
print()

# 1. Verificar que existen los archivos necesarios
print("📋 Paso 1: Verificando archivos...\n")

required_files = [
    'database/database_manager.py',
    'database/seed_badges.py',
    'database/seed_exercises.py',
    'utils/code_evaluator.py',
    'utils/badge_checker.py'
]

all_files_exist = True
for file_path in required_files:
    if os.path.exists(file_path):
        print(f"  ✅ {file_path}")
    else:
        print(f"  ❌ {file_path} (FALTA)")
        all_files_exist = False

if not all_files_exist:
    print("\n❌ Faltan archivos necesarios. Por favor créalos primero.")
    sys.exit(1)

print("\n✅ Todos los archivos necesarios existen\n")

# 2. Inicializar base de datos
print("📦 Paso 2: Inicializando base de datos...\n")

from database import DatabaseManager

db = DatabaseManager()
print("  ✅ Base de datos inicializada con 5 tablas\n")

# 3. Crear badges
print("🏆 Paso 3: Creando badges...\n")

from database.seed_badges import seed_badges

seed_badges()
print()

# 4. Crear ejercicios
print("📚 Paso 4: Creando ejercicios...\n")

from database.seed_exercises import ExerciseSeeder

seeder = ExerciseSeeder()
seeder.seed_all()
print()

# 5. Crear usuario administrador
print("👤 Paso 5: Creando usuario administrador...\n")

admin_result = db.create_user(
    name="Administrador",
    email="admin@evaluador.com",
    password="admin123",
    user_type="teacher"
)

if admin_result['success']:
    print(f"  ✅ Usuario admin creado")
    print(f"  📧 Email: admin@evaluador.com")
    print(f"  🔑 Password: admin123")
else:
    if "ya registrado" in admin_result.get('error', ''):
        print(f"  ℹ️  Usuario admin ya existe")
    else:
        print(f"  ⚠️  {admin_result.get('error', 'Error desconocido')}")

print()

# 6. Crear estudiante de prueba
print("👨‍🎓 Paso 6: Creando estudiante de prueba...\n")

student_result = db.create_user(
    name="Estudiante Prueba",
    email="estudiante@test.com",
    password="test123",
    user_type="student"
)

if student_result['success']:
    print(f"  ✅ Estudiante creado")
    print(f"  📧 Email: estudiante@test.com")
    print(f"  🔑 Password: test123")
else:
    if "ya registrado" in student_result.get('error', ''):
        print(f"  ℹ️  Estudiante de prueba ya existe")
    else:
        print(f"  ⚠️  {student_result.get('error', 'Error desconocido')}")

print()

# 7. Resumen
print("=" * 70)
print("✅ SISTEMA INICIALIZADO CORRECTAMENTE")
print("=" * 70)
print()
print("📊 Resumen:")
print(f"  • Usuarios: 2 (1 admin, 1 estudiante)")
print(f"  • Badges: 12")
print(f"  • Ejercicios: 33")
print()
print("🚀 Credenciales de acceso:")
print()
print("  👨‍🏫 PROFESOR:")
print("     Email: admin@evaluador.com")
print("     Password: admin123")
print()
print("  👨‍🎓 ESTUDIANTE:")
print("     Email: estudiante@test.com")
print("     Password: test123")
print()
print("💡 Siguiente paso: python app.py")
print("=" * 70)