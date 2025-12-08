"""
Script para limpiar usuarios de la base de datos
Mantiene: ejercicios, badges
Elimina: usuarios, evaluaciones, user_badges
"""

import sqlite3
import os
from datetime import datetime

def clean_users_database(db_path='./evaluador.db'):
    """
    Limpia usuarios de la base de datos manteniendo ejercicios y badges
    """
    
    # Verificar que el archivo existe
    if not os.path.exists(db_path):
        print(f"❌ Error: No se encontró la base de datos en {db_path}")
        return False
    
    # Hacer backup antes de hacer cambios
    backup_path = f"evaluador_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
    
    try:
        # Crear backup
        print(f"📦 Creando backup en: {backup_path}")
        import shutil
        shutil.copy2(db_path, backup_path)
        print(f"✅ Backup creado exitosamente")
        
        # Conectar a la base de datos
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Obtener estadísticas ANTES de limpiar
        print("\n" + "="*60)
        print("📊 ESTADÍSTICAS ANTES DE LIMPIAR")
        print("="*60)
        
        cursor.execute("SELECT COUNT(*) FROM users")
        users_count = cursor.fetchone()[0]
        print(f"  👥 Usuarios: {users_count}")
        
        cursor.execute("SELECT COUNT(*) FROM evaluations")
        evaluations_count = cursor.fetchone()[0]
        print(f"  📝 Evaluaciones: {evaluations_count}")
        
        cursor.execute("SELECT COUNT(*) FROM user_badges")
        user_badges_count = cursor.fetchone()[0]
        print(f"  🏆 User Badges: {user_badges_count}")
        
        cursor.execute("SELECT COUNT(*) FROM exercises")
        exercises_count = cursor.fetchone()[0]
        print(f"  📚 Ejercicios: {exercises_count}")
        
        cursor.execute("SELECT COUNT(*) FROM badges")
        badges_count = cursor.fetchone()[0]
        print(f"  🎖️  Badges: {badges_count}")
        
        # Confirmar antes de continuar
        print("\n" + "="*60)
        print("⚠️  ADVERTENCIA")
        print("="*60)
        print(f"  Se eliminarán {users_count} usuarios")
        print(f"  Se eliminarán {evaluations_count} evaluaciones")
        print(f"  Se eliminarán {user_badges_count} relaciones user-badge")
        print(f"  SE MANTENDRÁN {exercises_count} ejercicios")
        print(f"  SE MANTENDRÁN {badges_count} badges")
        print("="*60)
        
        confirmacion = input("\n¿Estás seguro de continuar? (escribe 'SI' para confirmar): ")
        
        if confirmacion.upper() != 'SI':
            print("\n❌ Operación cancelada por el usuario")
            conn.close()
            return False
        
        print("\n🧹 Iniciando limpieza...")
        
        # PASO 1: Eliminar relaciones user_badges
        print("\n  🔄 Eliminando relaciones user_badges...")
        cursor.execute("DELETE FROM user_badges")
        deleted_user_badges = cursor.rowcount
        print(f"     ✅ {deleted_user_badges} relaciones eliminadas")
        
        # PASO 2: Eliminar evaluaciones
        print("\n  🔄 Eliminando evaluaciones...")
        cursor.execute("DELETE FROM evaluations")
        deleted_evaluations = cursor.rowcount
        print(f"     ✅ {deleted_evaluations} evaluaciones eliminadas")
        
        # PASO 3: Eliminar usuarios
        print("\n  🔄 Eliminando usuarios...")
        cursor.execute("DELETE FROM users")
        deleted_users = cursor.rowcount
        print(f"     ✅ {deleted_users} usuarios eliminados")
        
        # PASO 4: Resetear autoincrement de las tablas limpiadas
        print("\n  🔄 Reseteando contadores autoincrement...")
        cursor.execute("DELETE FROM sqlite_sequence WHERE name='users'")
        cursor.execute("DELETE FROM sqlite_sequence WHERE name='evaluations'")
        cursor.execute("DELETE FROM sqlite_sequence WHERE name='user_badges'")
        print(f"     ✅ Contadores reseteados")
        
        # Guardar cambios
        conn.commit()
        
        # Verificar estadísticas DESPUÉS de limpiar
        print("\n" + "="*60)
        print("📊 ESTADÍSTICAS DESPUÉS DE LIMPIAR")
        print("="*60)
        
        cursor.execute("SELECT COUNT(*) FROM users")
        users_after = cursor.fetchone()[0]
        print(f"  👥 Usuarios: {users_after}")
        
        cursor.execute("SELECT COUNT(*) FROM evaluations")
        evaluations_after = cursor.fetchone()[0]
        print(f"  📝 Evaluaciones: {evaluations_after}")
        
        cursor.execute("SELECT COUNT(*) FROM user_badges")
        user_badges_after = cursor.fetchone()[0]
        print(f"  🏆 User Badges: {user_badges_after}")
        
        cursor.execute("SELECT COUNT(*) FROM exercises")
        exercises_after = cursor.fetchone()[0]
        print(f"  📚 Ejercicios: {exercises_after} ✅ MANTENIDOS")
        
        cursor.execute("SELECT COUNT(*) FROM badges")
        badges_after = cursor.fetchone()[0]
        print(f"  🎖️  Badges: {badges_after} ✅ MANTENIDOS")
        
        # Cerrar conexión
        conn.close()
        
        print("\n" + "="*60)
        print("✅ LIMPIEZA COMPLETADA EXITOSAMENTE")
        print("="*60)
        print(f"  📦 Backup guardado en: {backup_path}")
        print(f"  🗑️  {deleted_users} usuarios eliminados")
        print(f"  🗑️  {deleted_evaluations} evaluaciones eliminadas")
        print(f"  🗑️  {deleted_user_badges} relaciones eliminadas")
        print(f"  ✅ {exercises_after} ejercicios PRESERVADOS")
        print(f"  ✅ {badges_after} badges PRESERVADOS")
        print("="*60)
        
        return True
        
    except Exception as e:
        print(f"\n❌ ERROR durante la limpieza: {str(e)}")
        print(f"\n💡 SOLUCIÓN: Restaura desde el backup: {backup_path}")
        return False


def restore_backup(backup_path, db_path='./evaluador.db'):
    """
    Restaura la base de datos desde un backup
    """
    try:
        import shutil
        shutil.copy2(backup_path, db_path)
        print(f"✅ Base de datos restaurada desde: {backup_path}")
        return True
    except Exception as e:
        print(f"❌ Error al restaurar: {str(e)}")
        return False


if __name__ == '__main__':
    import sys
    
    print("="*60)
    print("🧹 LIMPIADOR DE USUARIOS - BASE DE DATOS")
    print("="*60)
    print()
    
    # Verificar si se pasa una ruta personalizada
    if len(sys.argv) > 1:
        db_path = sys.argv[1]
    else:
        db_path = './evaluador.db'
    
    print(f"📂 Base de datos: {db_path}")
    print()
    
    # Ejecutar limpieza
    success = clean_users_database(db_path)
    
    if success:
        print("\n✅ Proceso completado correctamente")
        print("\n💡 SIGUIENTE PASO:")
        print("   Puedes recrear usuarios de prueba ejecutando:")
        print("   python init_system.py")
    else:
        print("\n❌ Proceso finalizado con errores")
    
    print()