# 🐍 Sistema de Evaluación Automática de Código Python

## 📋 Estructura del Proyecto
```
Evaluador/
├── app.py                 # Aplicación Flask principal
├── config.py              # Configuraciones
├── requirements.txt       # Dependencias
│
├── models/                # Modelos de datos
├── controllers/           # Controladores (lógica de negocio)
├── utils/                 # Utilidades
├── database/              # Base de datos y seeds
├── views/templates/       # Templates HTML
├── static/                # CSS, JS, imágenes
└── tests/                 # Tests unitarios
```

## 🚀 Instalación

### 1. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 2. Inicializar base de datos
```bash
cd database
python init_db.py
python seed_badges.py
python seed_exercises.py
```

### 3. Ejecutar aplicación
```bash
python app.py
```

La aplicación estará disponible en: http://localhost:5000

## 📚 Documentación

- **API Endpoints**: Ver `docs/API.md`
- **Arquitectura**: Ver `docs/ARCHITECTURE.md`

## 🔧 Configuración

Edita `config.py` para modificar:
- Secret key
- Timeout de ejecución
- Configuración de sesiones
- Límites de carga

## 🧪 Tests
```bash
python -m pytest tests/
```

## 📝 Migración Completada

✅ Proyecto reorganizado según arquitectura MVC
✅ Base de datos actualizada con 5 tablas
✅ Sistema de badges implementado
✅ Motor de evaluación mejorado
