# DJANGO · Comandos para la carga y manejo de datos

## Estructura del comando personalizado

Para crear comandos administrativos en Django usa la convención:

```bash
mkdir -p core/management/commands
```

Dentro de ese directorio se coloca cada comando como un módulo separado. En este proyecto ya existe el comando `seed_data`, ubicado en `core/management/commands/seed_data.py`. Su esqueleto es el siguiente:

```python
from django.core.management.base import BaseCommand

class Command(BaseCommand):
    help = 'Descripción del comando'

    def add_arguments(self, parser):
        # Definir flags/argumentos opcionales
        parser.add_argument('--clear', action='store_true', help='Limpiar datos previos')

    def handle(self, *args, **options):
        # Lógica principal
        if options['clear']:
            self.stdout.write(self.style.WARNING('Eliminando datos existentes...'))
            # ... operaciones de borrado ...

        # ... operaciones de carga ...
        self.stdout.write(self.style.SUCCESS('✓ Seeder completado'))
```

## Carga inicial de datos

El comando `seed_data` prepara el entorno con datos realistas (usuarios, cartas, equipos). Para ejecutar la carga sin validaciones manuales basta con lanzar:

```bash
python manage.py seed_data
```

Esto genera:
- 10 naciones
- 10 ligas
- 12 posiciones
- 30 usuarios
- 150 cartas de jugadores
- 50 equipos (con composición válida)

> Nota: el comando crea la información sin solicitar confirmaciones adicionales, similar a “cargar 100 direcciones sin comprobaciones”.

Si necesitas reiniciar los datos antes de la carga, utiliza la bandera `--clear`:

```bash
python manage.py seed_data --clear
```

Esta variante borra primero las relaciones (`TeamCard`), cartas, equipos, usuarios, ligas, posiciones y naciones antes de volver a generarlos.

## Lanzar el comando de carga

1. Activa tu entorno virtual (`source venv/bin/activate`).
2. Ejecuta migraciones si es necesario (`python manage.py migrate`).
3. Lanza el comando correspondiente, por ejemplo:
   ```bash
   python manage.py seed_data
   ```
4. Revisa la salida en consola; el comando reporta cada bloque creado y muestra un resumen final.

## Operaciones útiles

Puedes combinar este comando con consultas ORM para validar los datos, por ejemplo:

```python
from core.models import Card
Card.objects.filter(position__position='GK').count()
```

La documentación oficial de consultas en Django se encuentra en:
https://docs.djangoproject.com/en/5.1/topics/db/queries/
