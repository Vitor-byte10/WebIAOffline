"""
Seed de los 33 ejercicios obligatorios
Distribuidos en 6 categorías con test cases completos
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.database_manager import DatabaseManager
import json


class ExerciseSeeder:
    def __init__(self):
        self.db = DatabaseManager()
        self.exercises_created = 0
        
    def seed_all(self):
        """Insertar todos los ejercicios"""
        print("=" * 70)
        print("📚 SEED DE 33 EJERCICIOS OBLIGATORIOS")
        print("=" * 70)
        print()
        
        self.seed_variables()
        self.seed_condicionales()
        self.seed_bucles()
        self.seed_funciones()
        self.seed_listas()
        self.seed_poo()
        
        print()
        print("=" * 70)
        print(f"✅ SEED COMPLETADO: {self.exercises_created} ejercicios creados")
        print("=" * 70)
    
    def create_exercise(self, title, description, difficulty, template_code, test_cases, topic):
        """Helper para crear ejercicio"""
        exercise_id = self.db.create_exercise(
            title=title,
            description=description,
            difficulty=difficulty,
            template_code=template_code,
            test_cases=json.dumps(test_cases),
            topic=topic
        )
        self.exercises_created += 1
        print(f"  ✅ {title}")
        return exercise_id
    
    # ==================== CATEGORÍA 1: VARIABLES (5 ejercicios) ====================
    
    def seed_variables(self):
        """Ejercicios de variables (5)"""
        print("📦 VARIABLES (5 ejercicios)\n")
        
        # Ejercicio 1: Suma de números
        self.create_exercise(
            title="Suma de dos números",
            description="Pide dos números al usuario y muestra su suma",
            difficulty="Fácil",
            template_code="""# Pide dos números y muestra su suma
num1 = int(input())
num2 = int(input())
# Tu código aquí
""",
            test_cases=[
                {"input": ["5", "3"], "expected_output": "8", "description": "5 + 3 = 8"},
                {"input": ["10", "20"], "expected_output": "30", "description": "10 + 20 = 30"},
                {"input": ["0", "0"], "expected_output": "0", "description": "0 + 0 = 0"},
                {"input": ["-5", "5"], "expected_output": "0", "description": "-5 + 5 = 0"}
            ],
            topic="variables"
        )
        
        # Ejercicio 2: Área de rectángulo
        self.create_exercise(
            title="Área de un rectángulo",
            description="Calcula el área de un rectángulo dados su base y altura",
            difficulty="Fácil",
            template_code="""# Calcula el área de un rectángulo
base = float(input())
altura = float(input())
# Tu código aquí
""",
            test_cases=[
                {"input": ["5", "3"], "expected_output": "15.0", "description": "5 * 3 = 15"},
                {"input": ["10", "2"], "expected_output": "20.0", "description": "10 * 2 = 20"},
                {"input": ["7.5", "4"], "expected_output": "30.0", "description": "7.5 * 4 = 30"}
            ],
            topic="variables"
        )
        
        # Ejercicio 3: Celsius a Fahrenheit
        self.create_exercise(
            title="Conversión Celsius a Fahrenheit",
            description="Convierte una temperatura de Celsius a Fahrenheit. Fórmula: F = C * 9/5 + 32",
            difficulty="Fácil",
            template_code="""# Convierte Celsius a Fahrenheit
celsius = float(input())
# Tu código aquí
# Fórmula: fahrenheit = celsius * 9/5 + 32
""",
            test_cases=[
                {"input": ["0"], "expected_output": "32.0", "description": "0°C = 32°F"},
                {"input": ["100"], "expected_output": "212.0", "description": "100°C = 212°F"},
                {"input": ["37"], "expected_output": "98.6", "description": "37°C = 98.6°F"}
            ],
            topic="variables"
        )
        
        # Ejercicio 4: Promedio de tres números
        self.create_exercise(
            title="Promedio de tres números",
            description="Calcula el promedio de tres números ingresados",
            difficulty="Fácil",
            template_code="""# Calcula el promedio de tres números
num1 = float(input())
num2 = float(input())
num3 = float(input())
# Tu código aquí
""",
            test_cases=[
                {"input": ["10", "20", "30"], "expected_output": "20.0", "description": "(10+20+30)/3 = 20"},
                {"input": ["5", "5", "5"], "expected_output": "5.0", "description": "(5+5+5)/3 = 5"},
                {"input": ["8", "9", "10"], "expected_output": "9.0", "description": "(8+9+10)/3 = 9"}
            ],
            topic="variables"
        )
        
        # Ejercicio 5: Índice de Masa Corporal (IMC)
        self.create_exercise(
            title="Cálculo del IMC",
            description="Calcula el Índice de Masa Corporal. Fórmula: IMC = peso / (altura^2)",
            difficulty="Fácil",
            template_code="""# Calcula el IMC
peso = float(input())  # en kilogramos
altura = float(input())  # en metros
# Tu código aquí
# Fórmula: imc = peso / (altura ** 2)
# Redondea a 2 decimales
""",
            test_cases=[
                {"input": ["70", "1.75"], "expected_output": "22.86", "description": "70kg / 1.75m^2"},
                {"input": ["80", "1.80"], "expected_output": "24.69", "description": "80kg / 1.80m^2"},
                {"input": ["60", "1.65"], "expected_output": "22.04", "description": "60kg / 1.65m^2"}
            ],
            topic="variables"
        )
        
        print()
    
    # ==================== CATEGORÍA 2: CONDICIONALES (6 ejercicios) ====================
    
    def seed_condicionales(self):
        """Ejercicios de condicionales (6)"""
        print("🔀 CONDICIONALES (6 ejercicios)\n")
        
        # Ejercicio 6: Mayor de dos números
        self.create_exercise(
            title="Mayor de dos números",
            description="Determina cuál de dos números es mayor",
            difficulty="Fácil",
            template_code="""# Encuentra el mayor de dos números
num1 = int(input())
num2 = int(input())
# Tu código aquí
""",
            test_cases=[
                {"input": ["10", "5"], "expected_output": "10", "description": "10 es mayor que 5"},
                {"input": ["3", "8"], "expected_output": "8", "description": "8 es mayor que 3"},
                {"input": ["5", "5"], "expected_output": "5", "description": "Son iguales"}
            ],
            topic="condicionales"
        )
        
        # Ejercicio 7: Par o Impar
        self.create_exercise(
            title="Número par o impar",
            description="Determina si un número es par o impar",
            difficulty="Fácil",
            template_code="""# Determina si es par o impar
numero = int(input())
# Tu código aquí
# Imprime "Par" o "Impar"
""",
            test_cases=[
                {"input": ["4"], "expected_output": "Par", "description": "4 es par"},
                {"input": ["7"], "expected_output": "Impar", "description": "7 es impar"},
                {"input": ["0"], "expected_output": "Par", "description": "0 es par"}
            ],
            topic="condicionales"
        )
        
        # Ejercicio 8: Puede votar
        self.create_exercise(
            title="¿Puede votar?",
            description="Determina si una persona puede votar (mayor o igual a 18 años)",
            difficulty="Fácil",
            template_code="""# Verifica si puede votar
edad = int(input())
# Tu código aquí
# Imprime "Puede votar" o "No puede votar"
""",
            test_cases=[
                {"input": ["18"], "expected_output": "Puede votar", "description": "18 años puede votar"},
                {"input": ["25"], "expected_output": "Puede votar", "description": "25 años puede votar"},
                {"input": ["15"], "expected_output": "No puede votar", "description": "15 años no puede votar"}
            ],
            topic="condicionales"
        )
        
        # Ejercicio 9: Mayor de tres números
        self.create_exercise(
            title="Mayor de tres números",
            description="Encuentra el mayor de tres números",
            difficulty="Medio",
            template_code="""# Encuentra el mayor de tres números
num1 = int(input())
num2 = int(input())
num3 = int(input())
# Tu código aquí
""",
            test_cases=[
                {"input": ["10", "5", "8"], "expected_output": "10", "description": "10 es el mayor"},
                {"input": ["3", "15", "7"], "expected_output": "15", "description": "15 es el mayor"},
                {"input": ["5", "5", "5"], "expected_output": "5", "description": "Todos iguales"}
            ],
            topic="condicionales"
        )
        
        # Ejercicio 10: Calificación en letra
        self.create_exercise(
            title="Convertir nota a letra",
            description="Convierte una calificación numérica a letra (A: 90-100, B: 80-89, C: 70-79, D: 60-69, F: <60)",
            difficulty="Medio",
            template_code="""# Convierte nota a letra
nota = int(input())
# Tu código aquí
# A: 90-100, B: 80-89, C: 70-79, D: 60-69, F: <60
""",
            test_cases=[
                {"input": ["95"], "expected_output": "A", "description": "95 es A"},
                {"input": ["85"], "expected_output": "B", "description": "85 es B"},
                {"input": ["75"], "expected_output": "C", "description": "75 es C"},
                {"input": ["65"], "expected_output": "D", "description": "65 es D"},
                {"input": ["50"], "expected_output": "F", "description": "50 es F"}
            ],
            topic="condicionales"
        )
        
        # Ejercicio 11: Año bisiesto
        self.create_exercise(
            title="Año bisiesto",
            description="Determina si un año es bisiesto (divisible por 4 pero no por 100, excepto si es divisible por 400)",
            difficulty="Medio",
            template_code="""# Verifica si es año bisiesto
anio = int(input())
# Tu código aquí
# Imprime "Bisiesto" o "No bisiesto"
# Regla: divisible por 4 Y (no divisible por 100 O divisible por 400)
""",
            test_cases=[
                {"input": ["2020"], "expected_output": "Bisiesto", "description": "2020 es bisiesto"},
                {"input": ["2021"], "expected_output": "No bisiesto", "description": "2021 no es bisiesto"},
                {"input": ["2000"], "expected_output": "Bisiesto", "description": "2000 es bisiesto"},
                {"input": ["1900"], "expected_output": "No bisiesto", "description": "1900 no es bisiesto"}
            ],
            topic="condicionales"
        )
        
        print()
    
    # ==================== CATEGORÍA 3: BUCLES (7 ejercicios) ====================
    
    def seed_bucles(self):
        """Ejercicios de bucles (7)"""
        print("🔁 BUCLES (7 ejercicios)\n")
        
        # Ejercicio 12: Tabla de multiplicar
        self.create_exercise(
            title="Tabla de multiplicar",
            description="Muestra la tabla de multiplicar de un número del 1 al 10",
            difficulty="Fácil",
            template_code="""# Tabla de multiplicar
numero = int(input())
# Tu código aquí
# Imprime cada línea en formato: numero x i = resultado
""",
            test_cases=[
                {"input": ["5"], "expected_output": "5 x 1 = 5\n5 x 2 = 10\n5 x 3 = 15\n5 x 4 = 20\n5 x 5 = 25\n5 x 6 = 30\n5 x 7 = 35\n5 x 8 = 40\n5 x 9 = 45\n5 x 10 = 50", "description": "Tabla del 5"}
            ],
            topic="bucles"
        )
        
        # Ejercicio 13: Suma de N números
        self.create_exercise(
            title="Suma de los primeros N números",
            description="Calcula la suma de los números del 1 hasta N",
            difficulty="Fácil",
            template_code="""# Suma de 1 hasta N
n = int(input())
# Tu código aquí
""",
            test_cases=[
                {"input": ["5"], "expected_output": "15", "description": "1+2+3+4+5 = 15"},
                {"input": ["10"], "expected_output": "55", "description": "1+2+...+10 = 55"},
                {"input": ["1"], "expected_output": "1", "description": "Solo 1"}
            ],
            topic="bucles"
        )
        
        # Ejercicio 14: Factorial
        self.create_exercise(
            title="Factorial de un número",
            description="Calcula el factorial de un número (n! = n * (n-1) * ... * 1)",
            difficulty="Medio",
            template_code="""# Calcula el factorial
n = int(input())
# Tu código aquí
""",
            test_cases=[
                {"input": ["5"], "expected_output": "120", "description": "5! = 120"},
                {"input": ["3"], "expected_output": "6", "description": "3! = 6"},
                {"input": ["0"], "expected_output": "1", "description": "0! = 1"}
            ],
            topic="bucles"
        )
        
        # Ejercicio 15: Números pares hasta N
        self.create_exercise(
            title="Números pares hasta N",
            description="Muestra todos los números pares desde 2 hasta N",
            difficulty="Fácil",
            template_code="""# Muestra números pares hasta N
n = int(input())
# Tu código aquí
# Imprime cada número en una línea
""",
            test_cases=[
                {"input": ["10"], "expected_output": "2\n4\n6\n8\n10", "description": "Pares hasta 10"},
                {"input": ["5"], "expected_output": "2\n4", "description": "Pares hasta 5"}
            ],
            topic="bucles"
        )
        
        # Ejercicio 16: Cuenta regresiva
        self.create_exercise(
            title="Cuenta regresiva",
            description="Muestra una cuenta regresiva desde N hasta 1, y luego '¡Despegue!'",
            difficulty="Fácil",
            template_code="""# Cuenta regresiva
n = int(input())
# Tu código aquí
# Al final imprime "¡Despegue!"
""",
            test_cases=[
                {"input": ["5"], "expected_output": "5\n4\n3\n2\n1\n¡Despegue!", "description": "Cuenta desde 5"},
                {"input": ["3"], "expected_output": "3\n2\n1\n¡Despegue!", "description": "Cuenta desde 3"}
            ],
            topic="bucles"
        )
        
        # Ejercicio 17: FizzBuzz
        self.create_exercise(
            title="FizzBuzz",
            description="Imprime números del 1 al N, pero: múltiplos de 3 → 'Fizz', múltiplos de 5 → 'Buzz', múltiplos de ambos → 'FizzBuzz'",
            difficulty="Medio",
            template_code="""# FizzBuzz
n = int(input())
# Tu código aquí
# Para cada número del 1 al N:
# - Si es múltiplo de 3 y 5: imprime "FizzBuzz"
# - Si es múltiplo de 3: imprime "Fizz"
# - Si es múltiplo de 5: imprime "Buzz"
# - Sino: imprime el número
""",
            test_cases=[
                {"input": ["15"], "expected_output": "1\n2\nFizz\n4\nBuzz\nFizz\n7\n8\nFizz\nBuzz\n11\nFizz\n13\n14\nFizzBuzz", "description": "FizzBuzz hasta 15"}
            ],
            topic="bucles"
        )
        
        # Ejercicio 18: Número primo
        self.create_exercise(
            title="Verificar número primo",
            description="Determina si un número es primo",
            difficulty="Medio",
            template_code="""# Verifica si es primo
n = int(input())
# Tu código aquí
# Imprime "Primo" o "No primo"
""",
            test_cases=[
                {"input": ["7"], "expected_output": "Primo", "description": "7 es primo"},
                {"input": ["10"], "expected_output": "No primo", "description": "10 no es primo"},
                {"input": ["2"], "expected_output": "Primo", "description": "2 es primo"},
                {"input": ["1"], "expected_output": "No primo", "description": "1 no es primo"}
            ],
            topic="bucles"
        )
        
        print()
    
    # ==================== CATEGORÍA 4: FUNCIONES (6 ejercicios) ====================
    
    def seed_funciones(self):
        """Ejercicios de funciones (6)"""
        print("⚙️  FUNCIONES (6 ejercicios)\n")
        
        # Ejercicio 19: Función suma
        self.create_exercise(
            title="Función suma",
            description="Crea una función que sume dos números y muestra el resultado",
            difficulty="Fácil",
            template_code="""# Crea una función suma
def sumar(a, b):
    # Tu código aquí
    pass

# Prueba tu función
num1 = int(input())
num2 = int(input())
resultado = sumar(num1, num2)
print(resultado)
""",
            test_cases=[
                {"input": ["5", "3"], "expected_output": "8", "description": "5 + 3 = 8"},
                {"input": ["10", "20"], "expected_output": "30", "description": "10 + 20 = 30"}
            ],
            topic="funciones"
        )
        
        # Ejercicio 20: Área de círculo
        self.create_exercise(
            title="Función área de círculo",
            description="Crea una función que calcule el área de un círculo (π * r²). Usa 3.14159 para π",
            difficulty="Fácil",
            template_code="""# Función área de círculo
def area_circulo(radio):
    # Tu código aquí
    # pi = 3.14159
    pass

radio = float(input())
resultado = area_circulo(radio)
print(round(resultado, 2))
""",
            test_cases=[
                {"input": ["5"], "expected_output": "78.54", "description": "Área con radio 5"},
                {"input": ["10"], "expected_output": "314.16", "description": "Área con radio 10"}
            ],
            topic="funciones"
        )
        
        # Ejercicio 21: Función es primo
        self.create_exercise(
            title="Función verificar primo",
            description="Crea una función que retorne True si un número es primo, False si no lo es",
            difficulty="Medio",
            template_code="""# Función es_primo
def es_primo(n):
    # Tu código aquí
    pass

numero = int(input())
if es_primo(numero):
    print("Primo")
else:
    print("No primo")
""",
            test_cases=[
                {"input": ["7"], "expected_output": "Primo", "description": "7 es primo"},
                {"input": ["10"], "expected_output": "No primo", "description": "10 no es primo"}
            ],
            topic="funciones"
        )
        
        # Ejercicio 22: Función potencia
        self.create_exercise(
            title="Función potencia",
            description="Crea una función que calcule base elevado a exponente (sin usar **)",
            difficulty="Medio",
            template_code="""# Función potencia
def potencia(base, exponente):
    # Tu código aquí (no uses **)
    pass

base = int(input())
exponente = int(input())
resultado = potencia(base, exponente)
print(resultado)
""",
            test_cases=[
                {"input": ["2", "3"], "expected_output": "8", "description": "2^3 = 8"},
                {"input": ["5", "2"], "expected_output": "25", "description": "5^2 = 25"},
                {"input": ["10", "0"], "expected_output": "1", "description": "10^0 = 1"}
            ],
            topic="funciones"
        )
        
        # Ejercicio 23: Función con múltiples retornos
        self.create_exercise(
            title="Función estadísticas",
            description="Crea una función que retorne el mínimo, máximo y promedio de tres números",
            difficulty="Medio",
            template_code="""# Función estadísticas
def estadisticas(a, b, c):
    # Tu código aquí
    # Retorna: minimo, maximo, promedio
    pass

num1 = int(input())
num2 = int(input())
num3 = int(input())
minimo, maximo, promedio = estadisticas(num1, num2, num3)
print(f"{minimo} {maximo} {promedio}")
""",
            test_cases=[
                {"input": ["5", "10", "15"], "expected_output": "5 15 10.0", "description": "Min=5, Max=15, Prom=10"},
                {"input": ["20", "10", "30"], "expected_output": "10 30 20.0", "description": "Min=10, Max=30, Prom=20"}
            ],
            topic="funciones"
        )
        
        # Ejercicio 24: Calculadora básica
        self.create_exercise(
            title="Calculadora con funciones",
            description="Crea funciones para sumar, restar, multiplicar y dividir. Lee operación y dos números, ejecuta la operación correcta",
            difficulty="Medio",
            template_code="""# Calculadora
def sumar(a, b):
    # Tu código aquí
    pass

def restar(a, b):
    # Tu código aquí
    pass

def multiplicar(a, b):
    # Tu código aquí
    pass

def dividir(a, b):
    # Tu código aquí
    pass

operacion = input()  # '+', '-', '*', '/'
num1 = float(input())
num2 = float(input())

if operacion == '+':
    print(sumar(num1, num2))
elif operacion == '-':
    print(restar(num1, num2))
elif operacion == '*':
    print(multiplicar(num1, num2))
elif operacion == '/':
    print(dividir(num1, num2))
""",
            test_cases=[
                {"input": ["+", "10", "5"], "expected_output": "15.0", "description": "10 + 5"},
                {"input": ["-", "10", "5"], "expected_output": "5.0", "description": "10 - 5"},
                {"input": ["*", "10", "5"], "expected_output": "50.0", "description": "10 * 5"},
                {"input": ["/", "10", "5"], "expected_output": "2.0", "description": "10 / 5"}
            ],
            topic="funciones"
        )
        
        print()
    
    # ==================== CATEGORÍA 5: LISTAS (6 ejercicios) ====================
    
    def seed_listas(self):
        """Ejercicios de listas (6)"""
        print("📋 LISTAS (6 ejercicios)\n")
        
        # Ejercicio 25: Promedio de lista
        self.create_exercise(
            title="Promedio de una lista",
            description="Calcula el promedio de los números en una lista",
            difficulty="Fácil",
            template_code="""# Promedio de lista
# La lista ya está definida
lista = [10, 20, 30, 40, 50]
# Tu código aquí
""",
            test_cases=[
                {"input": [], "expected_output": "30.0", "description": "Promedio de [10,20,30,40,50]"}
            ],
            topic="listas"
        )
        
        # Ejercicio 26: Máximo de lista
        self.create_exercise(
            title="Encontrar el máximo",
            description="Encuentra el número más grande en una lista (sin usar max())",
            difficulty="Fácil",
            template_code="""# Encuentra el máximo
lista = [45, 12, 78, 34, 90, 23]
# Tu código aquí (no uses max())
""",
            test_cases=[
                {"input": [], "expected_output": "90", "description": "Máximo es 90"}
            ],
            topic="listas"
        )
        
        # Ejercicio 27: Contar elementos
        self.create_exercise(
            title="Contar ocurrencias",
            description="Cuenta cuántas veces aparece un número en una lista",
            difficulty="Fácil",
            template_code="""# Contar ocurrencias
lista = [1, 2, 3, 2, 4, 2, 5]
numero = 2
# Tu código aquí
""",
            test_cases=[
                {"input": [], "expected_output": "3", "description": "El 2 aparece 3 veces"}
            ],
            topic="listas"
        )
        
        # Ejercicio 28: Invertir lista
        self.create_exercise(
            title="Invertir lista",
            description="Invierte el orden de los elementos de una lista (sin usar reverse())",
            difficulty="Medio",
            template_code="""# Invertir lista
lista = [1, 2, 3, 4, 5]
# Tu código aquí (no uses reverse())
# Imprime la lista invertida
""",
            test_cases=[
                {"input": [], "expected_output": "[5, 4, 3, 2, 1]", "description": "Lista invertida"}
            ],
            topic="listas"
        )
        
        # Ejercicio 29: Eliminar duplicados
        self.create_exercise(
            title="Eliminar duplicados",
            description="Elimina los elementos duplicados de una lista, manteniendo solo la primera aparición",
            difficulty="Medio",
            template_code="""# Eliminar duplicados
lista = [1, 2, 2, 3, 4, 3, 5]
# Tu código aquí
# Imprime la lista sin duplicados
""",
            test_cases=[
                {"input": [], "expected_output": "[1, 2, 3, 4, 5]", "description": "Sin duplicados"}
            ],
            topic="listas"
        )
        
        # Ejercicio 30: Ordenar lista
        self.create_exercise(
            title="Ordenar lista",
            description="Ordena una lista de menor a mayor (sin usar sort())",
            difficulty="Difícil",
            template_code="""# Ordenar lista
lista = [64, 34, 25, 12, 22, 11, 90]
# Tu código aquí (no uses sort())
# Puedes usar bubble sort u otro algoritmo
""",
            test_cases=[
                {"input": [], "expected_output": "[11, 12, 22, 25, 34, 64, 90]", "description": "Lista ordenada"}
            ],
            topic="listas"
        )
        
        print()
    
    # ==================== CATEGORÍA 6: POO (3 ejercicios) ====================
    
    def seed_poo(self):
        """Ejercicios de Programación Orientada a Objetos (3)"""
        print("🏗️  POO (3 ejercicios)\n")
        
        # Ejercicio 31: Clase Rectángulo
        self.create_exercise(
            title="Clase Rectángulo",
            description="Crea una clase Rectángulo con atributos base y altura, y métodos para calcular área y perímetro",
            difficulty="Difícil",
            template_code="""# Clase Rectángulo
class Rectangulo:
    def __init__(self, base, altura):
        # Tu código aquí
        pass
    
    def area(self):
        # Tu código aquí
        pass
    
    def perimetro(self):
        # Tu código aquí
        pass

# Prueba
rect = Rectangulo(5, 3)
print(rect.area())
print(rect.perimetro())
""",
            test_cases=[
                {"input": [], "expected_output": "15\n16", "description": "Área=15, Perímetro=16"}
            ],
            topic="poo"
        )
        
        # Ejercicio 32: Clase CuentaBancaria
        self.create_exercise(
            title="Clase CuentaBancaria",
            description="Crea una clase CuentaBancaria con saldo inicial, métodos depositar, retirar y consultar_saldo",
            difficulty="Difícil",
            template_code="""# Clase CuentaBancaria
class CuentaBancaria:
    def __init__(self, saldo_inicial):
        # Tu código aquí
        pass
    
    def depositar(self, cantidad):
        # Tu código aquí
        pass
    
    def retirar(self, cantidad):
        # Tu código aquí
        pass
    
    def consultar_saldo(self):
        # Tu código aquí
        pass

# Prueba
cuenta = CuentaBancaria(1000)
cuenta.depositar(500)
cuenta.retirar(200)
print(cuenta.consultar_saldo())
""",
            test_cases=[
                {"input": [], "expected_output": "1300", "description": "1000 + 500 - 200 = 1300"}
            ],
            topic="poo"
        )
        
        # Ejercicio 33: Clase Estudiante
        self.create_exercise(
            title="Clase Estudiante",
            description="Crea una clase Estudiante con nombre, edad y lista de notas. Incluye método para calcular promedio",
            difficulty="Difícil",
            template_code="""# Clase Estudiante
class Estudiante:
    def __init__(self, nombre, edad):
        # Tu código aquí
        self.notas = []
    
    def agregar_nota(self, nota):
        # Tu código aquí
        pass
    
    def calcular_promedio(self):
        # Tu código aquí
        pass
    
    def mostrar_info(self):
        # Tu código aquí
        # Imprime: "Nombre: [nombre], Edad: [edad], Promedio: [promedio]"
        pass

# Prueba
estudiante = Estudiante("Ana", 20)
estudiante.agregar_nota(90)
estudiante.agregar_nota(85)
estudiante.agregar_nota(95)
estudiante.mostrar_info()
""",
            test_cases=[
                {"input": [], "expected_output": "Nombre: Ana, Edad: 20, Promedio: 90.0", "description": "Info del estudiante"}
            ],
            topic="poo"
        )
        
        print()


def main():
    """Ejecutar seed"""
    seeder = ExerciseSeeder()
    seeder.seed_all()


if __name__ == '__main__':
    main()