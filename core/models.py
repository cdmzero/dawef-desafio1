from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone


class User(models.Model):
    nickname = models.CharField(max_length=100, unique=True)  
    password = models.CharField(max_length=100)
    mail = models.EmailField(unique=True)
    reg_date = models.DateField()

    def __str__(self):
        return self.nickname


class Nation(models.Model):
    name = models.CharField(max_length=100, unique=True)  

    def __str__(self):
        return self.name


class League(models.Model):
    name = models.CharField(max_length=100, unique=True)  
    nation = models.ForeignKey(Nation, on_delete=models.CASCADE, related_name='leagues')

    def __str__(self):
        return self.name


class Position(models.Model):
    position = models.CharField(max_length=10, unique=True)  
    meaning = models.CharField(max_length=100)
    type = models.CharField(max_length=50)

    def __str__(self):
        return f"Position: {self.position} — Meaning: {self.meaning} — Type: {self.type}"


class CardManager(models.Manager):
    """Manager para cartas activas (no eliminadas)"""
    def get_queryset(self):
        return super().get_queryset().filter(deleted_at__isnull=True)


class CardAllManager(models.Manager):
    """Manager para todas las cartas (incluyendo eliminadas)"""
    def get_queryset(self):
        return super().get_queryset()


class Card(models.Model):
    name = models.CharField(max_length=100, unique=True)   
    reg_date = models.DateField()
    deleted_at = models.DateTimeField(null=True, blank=True, default=None)

    position = models.ForeignKey(Position, on_delete=models.CASCADE, related_name='cards')
    nationality = models.ForeignKey(Nation, on_delete=models.CASCADE, related_name='cards')
    league = models.ForeignKey(League, on_delete=models.CASCADE, related_name='cards')

    mark_velocity = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    mark_pass = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    mark_physics = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    mark_defense = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    mark_dribbling = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    mark_rhythm = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )

    # Managers
    objects = CardManager()  # Manager por defecto: solo cartas activas
    all_objects = CardAllManager()  # Manager para todas las cartas

    def get_position_weights(self):
        """
        Retorna los pesos para cada estadística según la posición del jugador.
        Los pesos suman 1.0 para calcular una media ponderada normalizada.
        """
        position_code = self.position.position
        
        weights = {
            # Portero: defensa y física muy importantes
            'GK': {
                'mark_velocity': 0.05,
                'mark_pass': 0.10,
                'mark_physics': 0.30,
                'mark_defense': 0.40,
                'mark_dribbling': 0.05,
                'mark_rhythm': 0.10,
            },
            # Defensor Central: defensa y física muy importantes
            'CB': {
                'mark_velocity': 0.10,
                'mark_pass': 0.15,
                'mark_physics': 0.30,
                'mark_defense': 0.35,
                'mark_dribbling': 0.05,
                'mark_rhythm': 0.05,
            },
            # Laterales: velocidad, defensa y regate importantes
            'LB': {
                'mark_velocity': 0.25,
                'mark_pass': 0.15,
                'mark_physics': 0.15,
                'mark_defense': 0.20,
                'mark_dribbling': 0.15,
                'mark_rhythm': 0.10,
            },
            'RB': {
                'mark_velocity': 0.25,
                'mark_pass': 0.15,
                'mark_physics': 0.15,
                'mark_defense': 0.20,
                'mark_dribbling': 0.15,
                'mark_rhythm': 0.10,
            },
            # Mediocampista Defensivo: defensa, pase y física importantes
            'CDM': {
                'mark_velocity': 0.10,
                'mark_pass': 0.25,
                'mark_physics': 0.20,
                'mark_defense': 0.25,
                'mark_dribbling': 0.10,
                'mark_rhythm': 0.10,
            },
            # Mediocampista Central: pase, regate y ritmo importantes
            'CM': {
                'mark_velocity': 0.10,
                'mark_pass': 0.30,
                'mark_physics': 0.10,
                'mark_defense': 0.10,
                'mark_dribbling': 0.20,
                'mark_rhythm': 0.20,
            },
            # Mediocampista Ofensivo: pase, regate y ritmo muy importantes
            'CAM': {
                'mark_velocity': 0.10,
                'mark_pass': 0.25,
                'mark_physics': 0.05,
                'mark_defense': 0.05,
                'mark_dribbling': 0.30,
                'mark_rhythm': 0.25,
            },
            # Extremos: velocidad, regate y ritmo muy importantes
            'LM': {
                'mark_velocity': 0.25,
                'mark_pass': 0.10,
                'mark_physics': 0.05,
                'mark_defense': 0.05,
                'mark_dribbling': 0.30,
                'mark_rhythm': 0.25,
            },
            'RM': {
                'mark_velocity': 0.25,
                'mark_pass': 0.10,
                'mark_physics': 0.05,
                'mark_defense': 0.05,
                'mark_dribbling': 0.30,
                'mark_rhythm': 0.25,
            },
            # Delanteros laterales: velocidad, regate y ritmo muy importantes
            'LW': {
                'mark_velocity': 0.30,
                'mark_pass': 0.10,
                'mark_physics': 0.05,
                'mark_defense': 0.05,
                'mark_dribbling': 0.30,
                'mark_rhythm': 0.20,
            },
            'RW': {
                'mark_velocity': 0.30,
                'mark_pass': 0.10,
                'mark_physics': 0.05,
                'mark_defense': 0.05,
                'mark_dribbling': 0.30,
                'mark_rhythm': 0.20,
            },
            # Delantero Centro: física, velocidad, regate y ritmo importantes
            'ST': {
                'mark_velocity': 0.20,
                'mark_pass': 0.10,
                'mark_physics': 0.25,
                'mark_defense': 0.05,
                'mark_dribbling': 0.20,
                'mark_rhythm': 0.20,
            },
        }
        
        # Retornar pesos por defecto si la posición no está definida (pesos iguales)
        return weights.get(position_code, {
            'mark_velocity': 1/6,
            'mark_pass': 1/6,
            'mark_physics': 1/6,
            'mark_defense': 1/6,
            'mark_dribbling': 1/6,
            'mark_rhythm': 1/6,
        })

    def calculate_overall_rating(self):
        """
        Calcula la nota general de la carta usando media ponderada según la posición.
        Retorna un valor entre 0 y 100.
        """
        weights = self.get_position_weights()
        
        weighted_sum = (
            self.mark_velocity * weights['mark_velocity'] +
            self.mark_pass * weights['mark_pass'] +
            self.mark_physics * weights['mark_physics'] +
            self.mark_defense * weights['mark_defense'] +
            self.mark_dribbling * weights['mark_dribbling'] +
            self.mark_rhythm * weights['mark_rhythm']
        )
        
        return round(weighted_sum, 2)



    @property
    def overall_rating(self):
        """
        Propiedad que retorna la nota general calculada.
        Permite acceder como card.overall_rating
        """
        return self.calculate_overall_rating()

    def soft_delete(self):
        """
        Elimina la carta de forma suave (soft delete).
        Establece la fecha de eliminación en lugar de eliminar el registro.
        """
        self.deleted_at = timezone.now()
        self.save()

    def restore(self):
        """
        Restaura una carta eliminada.
        Establece deleted_at a None para reactivar la carta.
        """
        self.deleted_at = None
        self.save()

    @property
    def is_deleted(self):
        """
        Retorna True si la carta está eliminada (soft delete).
        """
        return self.deleted_at is not None

    def __str__(self):
        return self.name


class Team(models.Model):
    name = models.CharField(max_length=100, unique=True)  
    user = models.OneToOneField(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name='team'
    )

    def __str__(self):
        return self.name


def calculate_rating_players_team(self):
        """
        Calcula la nota general de los jugadores de un equipo
        Retorna un valor entre 0 y 100.
        """

def calculate_team_rating(self):
        """
        Calcula la nota general del equipo
        Retorna una lista de valores. 
        1. Media global del equipo. 
        2. Numero de jugadores del equipo.
        3. Numero de estrellas
        """
        # Valida si el equipo cumple con la composicion necesaria de jugadores en sus respectivas posiciones
        validated_team = self.validate_team_composition()
        
        # Si cumple con la validacion de equipo debemos calcular la media global.   
        if validated_team:
           
             # Sumamos las notas de todos jugadores de ese equipo y dividimos por el mismo numero. 

            existing_team_players = self.team.team_cards
            total_players = existing_team_players.count()

            general_mark == 0;
            star_rating == 2;
            response = [];

            # Recorremos todos los jugadores del equipo calculando su nota y lo suma a la variable
            for tp in existing_team_players:
                general_mark += self.overall_rating(tp)
            team_mark == general_mark / total_players

            # Sacamos dos decimales.
            team_mark = round(team_mark, 2)

            response.append.team_mark
            response.append.total_players

            # Vamos a calificar las estrellas del equipo con base a la nota obtenida del equipo
            if team_mark >= 0.00 <= 19.00:
                star_rating = 1
            elif team_mark >= 20.00 <= 39.00:
                star_rating == 2
            elif team_mark >= 40.00 <= 59.00:
                star_rating = 3
            elif team_mark >= 60.00 <=79.00:
                star_rating = 4
            else:
                star_rating = 5

            response.append.star_rating

            return response
        
        else:
            error = print("No es posible calcular la media del equipo porque no cumple con la composicion necesaria de jugadores")
            
            return error
            
   







class TeamCard(models.Model):
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='team_cards')
    card = models.ForeignKey(Card, on_delete=models.PROTECT, related_name='team_cards')

    class Meta:
        unique_together = ('team', 'card')   # para evitar cartas duplicadas en un mismo equipo

    def get_position_category(self, position_code):
        """
        Retorna la categoría de la posición del jugador.
        """
        # Porteros
        if position_code == 'GK':
            return 'portero'
        # Defensas (sin incluir porteros)
        elif position_code in ['CB', 'LB', 'RB']:
            return 'defensa'
        # Centrocampistas
        elif position_code in ['CDM', 'CM', 'CAM', 'LM', 'RM']:
            return 'centrocampista'
        # Delanteros
        elif position_code in ['LW', 'RW', 'ST']:
            return 'delantero'
        return None

    def validate_team_composition(self):
        """
        Valida que el equipo cumpla con las restricciones de composición.
        """
        from django.core.exceptions import ValidationError
        
        # Obtener todos los jugadores del equipo existentes (excluyendo el que se está agregando/modificando)
        existing_team_cards = self.team.team_cards.exclude(id=self.pk if self.pk else None)
        
        # Contar por categoría (empezar con los existentes)
        counts = {
            'portero': 0,
            'defensa': 0,
            'centrocampista': 0,
            'delantero': 0,
            'total': existing_team_cards.count()
        }
        
        # Contar jugadores existentes
        for tc in existing_team_cards:
            position_code = tc.card.position.position
            category = self.get_position_category(position_code)
            if category:
                counts[category] += 1
        
        # Agregar el jugador que se está agregando/modificando
        if self.card:
            position_code = self.card.position.position
            category = self.get_position_category(position_code)
            if category:
                counts[category] += 1
            counts['total'] += 1
        
        # Validar restricciones
        # Solo validar límites máximos siempre, y mínimos solo cuando el equipo está completo (23+ jugadores)
        errors = []
        
        # Validar límites máximos (siempre)
        if counts['portero'] > 3:
            errors.append(f'El equipo no puede tener más de 3 porteros. Actualmente tiene {counts["portero"]}.')
        
        if counts['defensa'] > 10:
            errors.append(f'El equipo no puede tener más de 10 defensas. Actualmente tiene {counts["defensa"]}.')
        
        if counts['centrocampista'] > 9:
            errors.append(f'El equipo no puede tener más de 9 centrocampistas. Actualmente tiene {counts["centrocampista"]}.')
        
        if counts['delantero'] > 6:
            errors.append(f'El equipo no puede tener más de 6 delanteros. Actualmente tiene {counts["delantero"]}.')
        
        if counts['total'] > 25:
            errors.append(f'El equipo no puede tener más de 25 jugadores. Actualmente tiene {counts["total"]}.')
        
        # Validar límites mínimos solo cuando el equipo está completo o casi completo (20+ jugadores)
        if counts['total'] >= 20:
            if counts['portero'] < 2:
                errors.append(f'El equipo debe tener entre 2 y 3 porteros. Actualmente tiene {counts["portero"]}.')
            
            if counts['defensa'] < 8:
                errors.append(f'El equipo debe tener entre 8 y 10 defensas. Actualmente tiene {counts["defensa"]}.')
            
            if counts['centrocampista'] < 6:
                errors.append(f'El equipo debe tener entre 6 y 9 centrocampistas. Actualmente tiene {counts["centrocampista"]}.')
            
            if counts['delantero'] < 5:
                errors.append(f'El equipo debe tener entre 5 y 6 delanteros. Actualmente tiene {counts["delantero"]}.')
        
        # Validar total mínimo solo cuando se intenta completar el equipo
        if counts['total'] >= 22 and counts['total'] < 23:
            errors.append(f'El equipo debe tener entre 23 y 25 jugadores. Actualmente tiene {counts["total"]}.')
        
        if errors:
            raise ValidationError(' '.join(errors))
        
        return True

    def clean(self):
        """
        Valida el modelo antes de guardar.
        """
        super().clean()
        if self.team and self.card:
            self.validate_team_composition()

    def save(self, *args, **kwargs):
        """
        Sobrescribe save para ejecutar validaciones.
        """
        # Permitir saltar validaciones con skip_validation=True (útil para seeders)
        skip_validation = kwargs.pop('skip_validation', False)
        if not skip_validation:
            self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.team.name} - {self.card.name}"
