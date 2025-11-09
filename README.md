# Ultimate Team - Sistema de Gestión de Equipos de Fútbol

Sistema de gestión de equipos de fútbol desarrollado con Django que permite gestionar usuarios, jugadores, equipos y sus composiciones con validaciones de reglas de juego.

## Requisitos Previos

- Python 3.8 o superior
- pip (gestor de paquetes de Python)
- Git (opcional, para clonar el repositorio)

## Instalación y Configuración

### 1. Clonar o descargar el proyecto

```bash
cd /ruta/donde/quieres/el/proyecto
# Si tienes el proyecto en un repositorio Git:
# git clone <url-del-repositorio>
```

### 2. Crear un entorno virtual

```bash
# Crear el entorno virtual
python3 -m venv venv

# Activar el entorno virtual
# En macOS/Linux:
source venv/bin/activate

# En Windows:
# venv\Scripts\activate
```

### 3. Instalar dependencias

```bash
pip install django==5.2.8
```

O si tienes un archivo `requirements.txt`:

```bash
pip install -r requirements.txt
```

### 4. Configurar la base de datos

La base de datos SQLite se encuentra en `data/db.sqlite3`. Si no existe, Django la creará automáticamente al ejecutar las migraciones.

```bash
# Crear las migraciones
python manage.py makemigrations

# Aplicar las migraciones
python manage.py migrate
```

### 5. Crear un superusuario (opcional pero recomendado)

```bash
python manage.py createsuperuser
```

Sigue las instrucciones para crear un usuario administrador.

### 6. Alternativa rápida con `setup.sh`

Si prefieres automatizar los pasos anteriores, el proyecto incluye el script `setup.sh`:

```bash
chmod +x setup.sh
./setup.sh
```

El script crea (si es necesario) y activa un entorno virtual en `venv`, instala dependencias, aplica migraciones y levanta el servidor en `http://127.0.0.1:9001/admin`. Tras arrancar, abre el panel de administración y muestra las credenciales de prueba (`admin` / `admin123`).

## Ejecutar el Proyecto

### Iniciar el servidor de desarrollo

```bash
python manage.py runserver
```

El servidor estará disponible en: `http://127.0.0.1:8000/`

### Acceder al panel de administración

1. Abre tu navegador y ve a: `http://127.0.0.1:8000/admin/`
2. Inicia sesión con las credenciales del superusuario creado

## Poblar la Base de Datos con Datos de Prueba

El proyecto incluye un seeder que genera datos de prueba:

### Ejecutar el seeder

```bash
python manage.py seed_data
```

### Limpiar y regenerar datos

```bash
python manage.py seed_data --clear
```

### Datos generados por el seeder

- **10 naciones** (España, Inglaterra, Francia, Alemania, Italia, Brasil, Argentina, Portugal, Países Bajos, Bélgica)
- **10 ligas** (La Liga, Premier League, Ligue 1, Bundesliga, Serie A, etc.)
- **12 posiciones** (GK, CB, LB, RB, CDM, CM, CAM, LM, RM, LW, RW, ST)
- **30 usuarios** con datos aleatorios
- **150 cartas de jugadores** con estadísticas realistas
- **50 equipos** con composiciones válidas (23-25 jugadores cada uno)

## Estructura del Proyecto


![Diagrama de entidades](diagrama.png)

```text
desafio-1/
├── core/                    # Aplicación principal
│   ├── models.py           # Modelos de datos
│   ├── admin.py            # Configuración del admin
│   ├── views.py            # Vistas (actualmente vacío)
│   ├── management/
│   │   └── commands/
│   │       └── seed_data.py  # Comando para generar datos de prueba
│   └── migrations/         # Migraciones de base de datos
├── ultimateTeam/           # Configuración del proyecto Django
│   ├── settings.py         # Configuración
│   ├── urls.py             # URLs principales
│   ├── wsgi.py             # Configuración WSGI
│   └── asgi.py             # Configuración ASGI
├── data/                   # Directorio de datos
│   └── db.sqlite3          # Base de datos SQLite
├── manage.py               # Script de gestión de Django
└── README.md               # Este archivo
```

## Modelos de Datos

### User (Usuario)

- `nickname`: Nombre de usuario único
- `password`: Contraseña
- `mail`: Email único
- `reg_date`: Fecha de registro

### Nation (Nación)

- `name`: Nombre de la nación (único)

### League (Liga)

- `name`: Nombre de la liga (único)
- `nation`: Relación con Nation

### Position (Posición)

- `position`: Código de posición (GK, CB, ST, etc.) - único
- `meaning`: Significado de la posición
- `type`: Tipo (Defensa, Mediocampo, Ataque)

### Card (Carta de Jugador)

- `name`: Nombre del jugador (único)
- `reg_date`: Fecha de registro
- `deleted_at`: Fecha y hora de eliminación; `null` indica que la carta sigue activa
- `position`: Posición del jugador
- `nationality`: Nacionalidad
- `league`: Liga
- Estadísticas (0-100):
  - `mark_velocity`: Velocidad
  - `mark_pass`: Pase
  - `mark_physics`: Física
  - `mark_defense`: Defensa
  - `mark_dribbling`: Regate
  - `mark_rhythm`: Ritmo
- **Nota General**: Se calcula automáticamente usando media ponderada según la posición

### Team (Equipo)

- `name`: Nombre del equipo (único)
- `user`: Usuario propietario (relación 1 a 1)

### TeamCard (Jugador en Equipo)

- `team`: Equipo
- `card`: Carta del jugador
- **Restricción**: Un jugador no puede estar dos veces en el mismo equipo

## Características Principales

### 1. Cálculo de Nota General

Cada carta de jugador tiene una nota general calculada automáticamente usando media ponderada según su posición:

- **Porteros (GK)**: Defensa (40%) y Física (30%) tienen más peso
- **Defensas (CB, LB, RB)**: Defensa y Física importantes
- **Centrocampistas (CDM, CM, CAM, LM, RM)**: Pase, Regate y Ritmo importantes
- **Delanteros (LW, RW, ST)**: Velocidad, Regate y Ritmo muy importantes

### 2. Validaciones de Composición de Equipos

Al asignar jugadores a un equipo, se validan automáticamente:

- **Porteros**: Entre 2 y 3 jugadores
- **Defensas**: Entre 8 y 10 jugadores
- **Centrocampistas**: Entre 6 y 9 jugadores
- **Delanteros**: Entre 5 y 6 jugadores
- **Total**: Entre 23 y 25 jugadores

### 3. Protección de Eliminación

- No se puede eliminar un jugador que esté asignado a algún equipo
- Primero debe eliminarse de todos los equipos desde la sección "Team Cards"

### 4. Relaciones

- **Usuario ↔ Equipo**: Relación 1 a 1 (cada usuario tiene máximo un equipo)
- **Equipo ↔ Jugadores**: Relación muchos a muchos (un equipo puede tener hasta 25 jugadores)
- **Jugador ↔ Equipos**: Un jugador puede estar en varios equipos diferentes

### 5. Soft Delete de Cartas

- **Campo `deleted_at`**: Cada carta guarda la fecha y hora en que fue eliminada lógicamente. Mientras el campo sea `null`, la carta es considerada activa y aparece en consultas regulares (`Card.objects`).
- **Consultas activas vs. todas**: Usa `Card.objects` para trabajar solo con cartas activas. Si necesitas incluir eliminadas, utiliza el manager `Card.all_objects`.
- **Acciones en Django Admin**: En la lista de cartas puedes filtrar por estado con el filtro `Status`, ejecutar la acción `Delete selected cards (soft delete)` para marcarlas como eliminadas o `Restore selected cards` para reactivarlas.
- **Métodos utilitarios**: Desde código puedes invocar `card.soft_delete()` para marcar una carta como eliminada y `card.restore()` para revertirla. Consulta `card.is_deleted` para conocer su estado.
- **Restricciones**: El soft delete no elimina relaciones existentes. Aún se impide eliminar cartas que estén protegidas por equipos; primero deben retirarse de sus equipos.

## Comandos Útiles

### Gestión de Base de Datos

```bash
# Crear migraciones
python manage.py makemigrations

# Aplicar migraciones
python manage.py migrate

# Ver estado de migraciones
python manage.py showmigrations
```

### Shell de Django

```bash
# Abrir shell interactivo
python manage.py shell

# Ejecutar código Python directamente
python manage.py shell -c "from core.models import Card; print(Card.objects.count())"
```

### Otros comandos

```bash
# Crear superusuario
python manage.py createsuperuser

# Ejecutar seeder
python manage.py seed_data

# Limpiar y regenerar datos
python manage.py seed_data --clear

# Verificar configuración
python manage.py check
```

## Ejemplos de Uso

### Consultar jugadores desde el shell

```python
from core.models import Card, Team, TeamCard

# Contar total de jugadores
Card.objects.count()

# Obtener jugadores de un equipo
team = Team.objects.first()
jugadores = team.team_cards.all()

# Ver nota general de un jugador
card = Card.objects.first()
print(card.overall_rating)

# Ver composición de un equipo
for tc in team.team_cards.all():
    print(f"{tc.card.name} - {tc.card.position.position} - Nota: {tc.card.overall_rating}")
```

### Consultar equipos válidos

```python
from core.models import Team, TeamCard

# Equipos con composición válida
teams = Team.objects.all()
for team in teams:
    cards = team.team_cards.all()
    gk_count = cards.filter(card__position__position='GK').count()
    df_count = cards.filter(card__position__position__in=['CB', 'LB', 'RB']).count()
    mc_count = cards.filter(card__position__position__in=['CDM', 'CM', 'CAM', 'LM', 'RM']).count()
    dl_count = cards.filter(card__position__position__in=['LW', 'RW', 'ST']).count()
    
    if (2 <= gk_count <= 3 and 8 <= df_count <= 10 and 
        6 <= mc_count <= 9 and 5 <= dl_count <= 6 and 
        23 <= cards.count() <= 25):
        print(f"{team.name}: VÁLIDO")
```

## Solución de Problemas

### Error: "ModuleNotFoundError: No module named 'ultimateTeam'"

Asegúrate de estar en el directorio raíz del proyecto y que el entorno virtual esté activado.

### Error: "django.db.utils.OperationalError: no such table"

Ejecuta las migraciones:

```bash
python manage.py migrate
```

### Error al ejecutar el seeder

Si hay datos existentes que causan conflictos:

```bash
python manage.py seed_data --clear
```

### La base de datos está corrupta

Elimina la base de datos y vuelve a crear:

```bash
rm data/db.sqlite3
python manage.py migrate
python manage.py seed_data
```

## Recursos Adicionales

- [Documentación de Django](https://docs.djangoproject.com/)
- [Tutorial de Django](https://docs.djangoproject.com/en/stable/intro/tutorial01/)

## Autor

Proyecto desarrollado para el desafío 1 de DAWEF.

## Licencia

Este proyecto es de uso educativo.

## Documentación Complementaria

- `docs/model_calls.txt`: resumen de managers, métodos y ejemplos de uso en shell, además de pasos para la administración web.
- `docs/data_commands.md`: guía para crear y ejecutar comandos de carga, incluyendo el seeder `seed_data` y referencias a las operaciones ORM de Django.

Además, la documentación general del proyecto se encuentra consolidada en `docs/index.md` y se complementa con el diagrama de entidades (ver más abajo).



Consulta estos archivos para ampliar detalles sobre el flujo de datos y operaciones disponibles.
