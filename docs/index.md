# Guía de Modelos y Comandos

## Índice

- [General](#general)
- [Crear un modelo desde cero](#crear-un-modelo-desde-cero)
- [Crear relaciones entre modelos](#crear-relaciones-entre-modelos)
- [Cómo Django interpreta las claves foráneas y tablas intermedias](#cómo-django-interpreta-las-claves-foráneas-y-tablas-intermedias)
- [Actualizar seeders con nuevos modelos o relaciones](#actualizar-seeders-con-nuevos-modelos-o-relaciones)
- [Modelos del desafío](#modelos-del-desafío)
  - [User](#user)
  - [Nation](#nation)
  - [League](#league)
  - [Position](#position)
  - [Card](#card)
  - [Team](#team)
  - [TeamCard](#teamcard)
- [Utilidades adicionales](#utilidades-adicionales)
- [Notas](#notas)
- [Ejemplos rápidos en shell](#ejemplos-rápidos-en-shell)
- [Ejemplos en el panel de administración](#ejemplos-en-el-panel-de-administración)

## General

- Todos los modelos heredan de `django.db.models.Model` y exponen el manager por defecto `objects`.
- Puedes combinar filtros, ordenamientos y agregaciones estándar de Django sobre cualquiera de los modelos.
- En los ejemplos se asume que ya hiciste `from core.models import ...` según corresponda.

## Crear un modelo desde cero

1. Edita `core/models.py` y define la clase del modelo:

   ```python
   class Stadium(models.Model):
       name = models.CharField(max_length=150, unique=True)
       capacity = models.PositiveIntegerField()
       city = models.CharField(max_length=120)

       def __str__(self):
           return self.name

       def is_big(self):
           return self.capacity >= 40000
   ```

2. Guarda el archivo y genera migraciones:

   ```bash
   python manage.py makemigrations
   ```

3. Aplica las migraciones:

   ```bash
   python manage.py migrate
   ```

4. Registra el modelo en `core/admin.py` para gestionarlo vía panel (`admin.site.register(Stadium)` o un `ModelAdmin`).
5. (Opcional) Crea métodos/propiedades adicionales en la clase para encapsular lógica (`is_big`, `@property`, managers personalizados, etc.).
6. Actualiza documentación y, si corresponde, escribe tests o seeders que creen instancias del nuevo modelo.
7. Usa el modelo en shell o vistas: `from core.models import Stadium; Stadium.objects.create(...)`.

## Crear relaciones entre modelos

1. Define los campos relacionales en el modelo (por ejemplo, un Equipo con referencia a un Estadio):

   ```python
   class Team(models.Model):
       name = models.CharField(max_length=100, unique=True)
       stadium = models.ForeignKey('Stadium', on_delete=models.SET_NULL, null=True, related_name='teams')

   # Explicación del campo stadium:
   # - 'Stadium': modelo destino. Se pueden usar comillas cuando la clase está definida más abajo.
   # - on_delete=models.SET_NULL: si se elimina el estadio, la referencia en Team queda en NULL (no se borra el equipo).
   # - null=True: permite que un equipo exista sin estadio asignado.
   # - related_name='teams': habilita el acceso inverso stadium.teams.all().
   ```

2. Ejecuta `python manage.py makemigrations` y `python manage.py migrate` para aplicar el cambio.
3. Opcional: actualiza el admin para mostrar/filtrar por la nueva relación (`list_display`, `list_filter`, etc.).
4. En el shell o vistas podrás acceder así: `team.stadium` o `stadium.teams.all()`.

   ```python
   from core.models import Stadium, Team

   stadium = Stadium.objects.create(name="Coliseo Central", capacity=52000, city="Madrid")
   team = Team.objects.create(name="Dragones FC", stadium=stadium)

   print(team.stadium.name)          # Coliseo Central
   for t in stadium.teams.all():
       print(t.name)
   ```

5. Si necesitas relaciones ManyToMany o OneToOne, usa `models.ManyToManyField` o `models.OneToOneField` siguiendo la misma secuencia de migraciones.

## Cómo Django interpreta las claves foráneas y tablas intermedias

- `ForeignKey`: Django crea automáticamente la columna `<nombre_campo>_id` en la tabla del modelo que define la relación.
  - En el ejemplo `Team.stadium`, la tabla `core_team` tendrá la columna `stadium_id`, que referencia la clave primaria de `core_stadium`.
  - Al acceder a `team.stadium`, Django resuelve la relación con una consulta JOIN interna. Al revés, `stadium.teams.all()` usa el `related_name` para filtrar por `stadium_id`.
  - Puedes controlar el comportamiento de eliminación con `on_delete` (SET_NULL, CASCADE, PROTECT, DO_NOTHING, etc.).
- `ManyToManyField`: Django crea una tabla intermedia (pivot) automáticamente, con las claves foráneas a ambos modelos.
  - Ejemplo típico: `players = models.ManyToManyField('Card', related_name='favorite_users')` en `User` generaría la tabla `core_user_players` con columnas `user_id` y `card_id`.
  - No necesitas declarar la tabla pivot; Django la administra y expone métodos como `user.players.add(card)` o `card.favorite_users.all()`.
  - Si necesitas atributos extra en la relación, define un modelo explícito (tabla intermedia manual) y usa `through=NombreDelModelo` en el `ManyToManyField`.
- `OneToOneField`: es un `ForeignKey` con restricción única (relación 1 a 1 en ambas direcciones). Django añade el índice único y permite acceder con `user.team` / `team.user` como si fuera un atributo directo.

## Actualizar seeders con nuevos modelos o relaciones

1. Abre `core/management/commands/seed_data.py`.
2. Crea o ajusta la sección donde se construyen los datos base, siguiendo los patrones existentes (por ejemplo, listas `*_data`, diccionarios para mapear claves, etc.).
3. Inserta la lógica para poblar el nuevo modelo antes de los que dependen de él (primero `Stadium`, luego `Team`).
4. Si agregaste relaciones, usa los objetos creados para vincularlos, por ejemplo:

   ```python
   stadium = Stadium.objects.create(...)
   Team.objects.create(name="Dragones FC", stadium=stadium)
   ```

5. Ejecuta `python manage.py seed_data --clear` para regenerar todo y validar que no haya errores.
6. Revisa la consola: el seeder reporta cada bloque creado; ajusta mensajes si es necesario.

## Modelos del desafío

### User

- Listar usuarios: `User.objects.all()`
- Buscar por nickname/email: `User.objects.filter(nickname__icontains="alex")`
- Relación con equipo: `user.team` (retorna `None` si no tiene equipo)

### Nation

- Listar naciones: `Nation.objects.all()`
- Obtener ligas relacionadas: `nation.leagues.all()`
- Listar cartas asociadas: `nation.cards.all()`

### League

- Listar ligas: `League.objects.all()`
- Filtrar por nación: `League.objects.filter(nation__name="España")`
- Cartas asociadas: `league.cards.all()`

### Position

- Listar posiciones registradas: `Position.objects.all()`
- Acceder a cartas por posición: `position.cards.all()`
- Atributos relevantes: `position.position` (código), `position.meaning`, `position.type`

### Card

#### Managers

- `Card.objects` → cartas activas (soft delete aplicado)
- `Card.all_objects` → todas las cartas (incluye eliminadas)

#### Llamadas frecuentes

- Alta de carta: `Card.objects.create(...)`
- Consulta de rating: `card.overall_rating`
- Soft delete: `card.soft_delete()`
- Restaurar: `card.restore()`
- Estado: `card.is_deleted`
- Equipos en los que participa: `card.team_cards.all()`

#### Filtros habituales

- Nacionalidad: `Card.objects.filter(nationality__name="Argentina")`
- Liga: `Card.objects.filter(league__name="Premier League")`
- Nota general mínima: `Card.objects.filter(mark_velocity__gte=80)` (recuerda que la nota global se calcula on-demand)

### Team

- Listar equipos: `Team.objects.all()`
- Acceder al usuario propietario: `team.user`
- Cartas asignadas: `team.team_cards.select_related("card")`
- Validar composición antes de guardar manualmente: usa `TeamCard` (ver sección siguiente)

### TeamCard

- Alta de relación: `TeamCard.objects.create(team=team, card=card)` (dispara validaciones de composición)
- Acceder a la posición categorizada: `team_card.get_position_category(card.position.position)`
- Validar composición explícitamente: `team_card.validate_team_composition()`
- Listar relaciones de un equipo: `team.team_cards.all()`

## Utilidades adicionales

- Ejecutar seed: `python manage.py seed_data` (usa managers con `skip_validation=True` sólo dentro del seeder)
- Eliminar datos de seed y regenerar: `python manage.py seed_data --clear`

## Notas

- El campo `deleted_at` de `Card` controla el soft delete. Si necesitas ignorar ese filtro, usa el manager `all_objects`.
- Las validaciones de `TeamCard` impiden desbalancear la plantilla: respeta los rangos (GK 2-3, DF 8-10, MC 6-9, DL 5-6, total 23-25).
- La propiedad `overall_rating` utiliza ponderaciones ajustadas por posición (ver `Card.get_position_weights`).

## Ejemplos rápidos en shell

_No se requiere login para realizar estos comandos._

Desde la terminal:

```bash
python manage.py shell
```

En la consola interactiva:

```python
from core.models import Card, Team, TeamCard, User

# Obtener cartas activas, imprimir nombre y nota
for card in Card.objects.select_related("position").order_by("-reg_date")[:5]:
    print(card.name, card.position.position, card.overall_rating)

# Restaurar una carta eliminada (requiere haber hecho soft delete antes)
card = Card.all_objects.filter(is_deleted=True).first()
if card:
    card.restore()
    print(f"Carta {card.name} restaurada")

# Consultar equipos y validar composición manual
team = Team.objects.prefetch_related("team_cards__card").first()
if team:
    print(team.name)
    for tc in team.team_cards.all():
        print(tc.card.name, tc.card.position.position)
    # Agregar una carta nueva (lanzará ValidationError si rompe composición)
    # TeamCard.objects.create(team=team, card=card_a_agregar)

# Buscar usuarios sin equipo asociado
for user in User.objects.filter(team__isnull=True):
    print("Usuario sin equipo:", user.nickname)
```

## Ejemplos en el panel de administración

1. Ejecuta `./setup.sh` o `python manage.py runserver 127.0.0.1:9001`.
2. Abre `http://127.0.0.1:9001/admin`.
3. Inicia sesión con `usuario: admin`, `contraseña: admin123`.
4. Desde el listado de cartas podrás aplicar los filtros `Status` y `Overall Rating`, realizar soft delete/restauraciones y ver los equipos asociados.
