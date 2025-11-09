from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import date, timedelta
import random
import string

from core.models import User, Nation, League, Position, Card, Team, TeamCard


class Command(BaseCommand):
    help = 'Genera datos de prueba: 30 usuarios, 150 cartas de jugadores y 50 equipos'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Elimina todos los datos existentes antes de crear nuevos',
        )

    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write(self.style.WARNING('Eliminando datos existentes...'))
            TeamCard.objects.all().delete()
            Card.objects.all().delete()
            Team.objects.all().delete()
            User.objects.all().delete()
            League.objects.all().delete()
            Position.objects.all().delete()
            Nation.objects.all().delete()

        # Crear naciones
        self.stdout.write('Creando naciones...')
        nations_data = [
            ('ESP', 'España'),
            ('ENG', 'Inglaterra'),
            ('FRA', 'Francia'),
            ('GER', 'Alemania'),
            ('ITA', 'Italia'),
            ('BRA', 'Brasil'),
            ('ARG', 'Argentina'),
            ('POR', 'Portugal'),
            ('NED', 'Países Bajos'),
            ('BEL', 'Bélgica'),
        ]
        
        nations = {}
        for nation_id, nation_name in nations_data:
            nation, created = Nation.objects.get_or_create(
                name=nation_name,
                defaults={}
            )
            nations[nation_id] = nation
            if created:
                self.stdout.write(f'  ✓ Creada nación: {nation_name}')

        # Crear ligas
        self.stdout.write('Creando ligas...')
        leagues_data = [
            ('LALIGA', 'La Liga', 'ESP'),
            ('PREMIER', 'Premier League', 'ENG'),
            ('LIGUE1', 'Ligue 1', 'FRA'),
            ('BUNDES', 'Bundesliga', 'GER'),
            ('SERIEA', 'Serie A', 'ITA'),
            ('BRASIL', 'Brasileirão', 'BRA'),
            ('ARGENT', 'Liga Profesional', 'ARG'),
            ('PRIMER', 'Primeira Liga', 'POR'),
            ('EREDIV', 'Eredivisie', 'NED'),
            ('PROLEA', 'Pro League', 'BEL'),
        ]
        
        leagues = {}
        for league_id, league_name, nation_id in leagues_data:
            league, created = League.objects.get_or_create(
                name=league_name,
                defaults={
                    'nation': nations[nation_id]
                }
            )
            leagues[league_id] = league
            if created:
                self.stdout.write(f'  ✓ Creada liga: {league_name}')

        # Crear posiciones
        self.stdout.write('Creando posiciones...')
        positions_data = [
            ('GK', 'Portero', 'Portero'),
            ('CB', 'Defensor Central', 'Defensa'),
            ('LB', 'Lateral Izquierdo', 'Defensa'),
            ('RB', 'Lateral Derecho', 'Defensa'),
            ('CDM', 'Mediocampista Defensivo', 'Mediocampo'),
            ('CM', 'Mediocampista Central', 'Mediocampo'),
            ('CAM', 'Mediocampista Ofensivo', 'Mediocampo'),
            ('LM', 'Extremo Izquierdo', 'Mediocampo'),
            ('RM', 'Extremo Derecho', 'Mediocampo'),
            ('LW', 'Delantero Izquierdo', 'Ataque'),
            ('RW', 'Delantero Derecho', 'Ataque'),
            ('ST', 'Delantero Centro', 'Ataque'),
        ]
        
        positions = {}
        for pos_id, meaning, pos_type in positions_data:
            position, created = Position.objects.get_or_create(
                position=pos_id,
                defaults={
                    'meaning': meaning,
                    'type': pos_type
                }
            )
            positions[pos_id] = position
            if created:
                self.stdout.write(f'  ✓ Creada posición: {pos_id} - {meaning}')

        # Crear 30 usuarios
        self.stdout.write('Creando 30 usuarios...')
        first_names = ['Alex', 'Carlos', 'David', 'Elena', 'Fernando', 'Gabriel', 'Hugo', 'Isabel', 
                      'Javier', 'Laura', 'Miguel', 'Natalia', 'Oscar', 'Patricia', 'Roberto', 'Sofia',
                      'Tomas', 'Valeria', 'Victor', 'Yolanda', 'Zoe', 'Adrian', 'Beatriz', 'Cristian',
                      'Daniela', 'Eduardo', 'Francisca', 'Gonzalo', 'Helena', 'Ivan']
        
        last_names = ['Garcia', 'Rodriguez', 'Martinez', 'Lopez', 'Gonzalez', 'Perez', 'Sanchez', 
                     'Ramirez', 'Torres', 'Flores', 'Rivera', 'Gomez', 'Diaz', 'Cruz', 'Morales',
                     'Ortiz', 'Gutierrez', 'Chavez', 'Ramos', 'Jimenez', 'Ruiz', 'Herrera', 'Medina',
                     'Aguilar', 'Vargas', 'Castro', 'Mendoza', 'Guerrero', 'Rojas', 'Silva']
        
        for i in range(1, 31):
            nickname = f'{random.choice(first_names)}{random.choice(last_names)}{random.randint(100, 999)}'
            email = f'{nickname.lower().replace(" ", "")}@example.com'
            
            # Asegurar que el nickname y email sean únicos
            while User.objects.filter(nickname=nickname).exists():
                nickname = f'{random.choice(first_names)}{random.choice(last_names)}{random.randint(1000, 9999)}'
            while User.objects.filter(mail=email).exists():
                email = f'{nickname.lower().replace(" ", "")}{random.randint(100, 999)}@example.com'
            
            reg_date = date.today() - timedelta(days=random.randint(1, 365))
            
            User.objects.get_or_create(
                nickname=nickname,
                defaults={
                    'password': ''.join(random.choices(string.ascii_letters + string.digits, k=12)),
                    'mail': email,
                    'reg_date': reg_date
                }
            )
        
        self.stdout.write(self.style.SUCCESS(f'  ✓ Creados 30 usuarios'))

        # Crear 150 cartas de jugadores
        self.stdout.write('Creando 150 cartas de jugadores...')
        
        # Nombres de jugadores realistas
        player_first_names = ['Lionel', 'Cristiano', 'Kylian', 'Erling', 'Mohamed', 'Karim', 'Robert', 
                             'Kevin', 'Luka', 'Virgil', 'Sadio', 'Neymar', 'Sergio', 'Manuel', 'Thibaut',
                             'Eden', 'Antoine', 'Paul', 'N\'Golo', 'Raphael', 'Marco', 'Joshua', 'Toni',
                             'Thomas', 'Leroy', 'Raheem', 'Harry', 'Marcus', 'Bruno', 'Casemiro',
                             'Federico', 'Lautaro', 'Angel', 'Paulo', 'Gabriel', 'Philippe', 'Ousmane',
                             'Frenkie', 'Matthijs', 'Memphis', 'Romelu', 'Eden', 'Jan', 'Toby', 'Youri',
                             'Bernardo', 'Joao', 'Ruben', 'Diogo', 'Cristiano', 'Pepe', 'Rafael', 'Andre',
                             'Vinicius', 'Rodrygo', 'Eder', 'Alisson', 'Fabinho', 'Roberto', 'Thiago',
                             'Pedri', 'Gavi', 'Ansu', 'Ferran', 'Marc-Andre', 'Manuel', 'Ilkay', 'Marco',
                             'Jamal', 'Alphonso', 'Christian', 'Gianluigi', 'Leonardo', 'Alessandro',
                             'Federico', 'Nicolo', 'Lorenzo', 'Giacomo', 'Dusan', 'Sergej', 'Luka',
                             'Ivan', 'Ante', 'Mateo', 'Josip', 'Marcel', 'Timo', 'Kai', 'Serge', 'Leroy',
                             'Julian', 'Florian', 'Jamal', 'Youssoufa', 'Kingsley', 'Aurelien', 'Eduardo',
                             'Randal', 'Ousmane', 'Achraf', 'Hakim', 'Yassine', 'Sofyan', 'Hirving',
                             'Raul', 'Carlos', 'Hector', 'Guillermo', 'Edson', 'Gabriel', 'Casemiro',
                             'Fabinho', 'Allan', 'Richarlison', 'Antony', 'Raphinha', 'Alisson', 'Ederson']
        
        player_last_names = ['Messi', 'Ronaldo', 'Mbappe', 'Haaland', 'Salah', 'Benzema', 'Lewandowski',
                            'De Bruyne', 'Modric', 'Van Dijk', 'Mane', 'Jr', 'Ramos', 'Neuer', 'Courtois',
                            'Hazard', 'Griezmann', 'Pogba', 'Kante', 'Varane', 'Reus', 'Kimmich', 'Kroos',
                            'Muller', 'Sane', 'Sterling', 'Kane', 'Rashford', 'Fernandes', 'Casemiro',
                            'Valverde', 'Martinez', 'Di Maria', 'Dybala', 'Jesus', 'Coutinho', 'Dembele',
                            'De Jong', 'De Ligt', 'Depay', 'Lukaku', 'Hazard', 'Vertonghen', 'Alderweireld',
                            'Tielemans', 'Silva', 'Cancelo', 'Dias', 'Jota', 'Ronaldo', 'Pepe', 'Leao',
                            'Silva', 'Junior', 'Rodrygo', 'Militao', 'Alisson', 'Fabinho', 'Firmino',
                            'Alcantara', 'Pedri', 'Gavi', 'Fati', 'Torres', 'ter Stegen', 'Neuer', 'Gundogan',
                            'Reus', 'Musiala', 'Davies', 'Pulisic', 'Donnarumma', 'Bonucci', 'Bastoni',
                            'Chiesa', 'Barella', 'Insigne', 'Raspadori', 'Vlahovic', 'Milinkovic-Savic',
                            'Modric', 'Perisic', 'Rebic', 'Kovacic', 'Brozovic', 'Sabitzer', 'Werner',
                            'Havertz', 'Gnabry', 'Sane', 'Brandt', 'Wirtz', 'Moukoko', 'Coman', 'Camavinga',
                            'Camavinga', 'Kolo Muani', 'Dembele', 'Hakimi', 'Ziyech', 'Bounou', 'Amrabat',
                            'Lozano', 'Jimenez', 'Vela', 'Herrera', 'Ochoa', 'Alvarez', 'Jesus', 'Casemiro',
                            'Fabinho', 'Allan', 'Richarlison', 'Antony', 'Raphinha', 'Alisson', 'Ederson']
        
        position_stats = {
            'GK': {'mark_velocity': (30, 60), 'mark_pass': (40, 70), 'mark_physics': (70, 95), 
                   'mark_defense': (60, 85), 'mark_dribbling': (30, 60), 'mark_rhythm': (40, 70)},
            'CB': {'mark_velocity': (50, 80), 'mark_pass': (50, 75), 'mark_physics': (70, 95), 
                   'mark_defense': (75, 95), 'mark_dribbling': (40, 70), 'mark_rhythm': (50, 75)},
            'LB': {'mark_velocity': (70, 95), 'mark_pass': (60, 85), 'mark_physics': (60, 85), 
                   'mark_defense': (60, 85), 'mark_dribbling': (60, 85), 'mark_rhythm': (70, 90)},
            'RB': {'mark_velocity': (70, 95), 'mark_pass': (60, 85), 'mark_physics': (60, 85), 
                   'mark_defense': (60, 85), 'mark_dribbling': (60, 85), 'mark_rhythm': (70, 90)},
            'CDM': {'mark_velocity': (50, 75), 'mark_pass': (70, 90), 'mark_physics': (65, 85), 
                    'mark_defense': (65, 85), 'mark_dribbling': (60, 80), 'mark_rhythm': (60, 80)},
            'CM': {'mark_velocity': (60, 85), 'mark_pass': (75, 95), 'mark_physics': (60, 85), 
                   'mark_defense': (55, 75), 'mark_dribbling': (65, 85), 'mark_rhythm': (70, 90)},
            'CAM': {'mark_velocity': (65, 85), 'mark_pass': (75, 95), 'mark_physics': (55, 80), 
                    'mark_defense': (40, 65), 'mark_dribbling': (75, 95), 'mark_rhythm': (75, 95)},
            'LM': {'mark_velocity': (75, 95), 'mark_pass': (65, 85), 'mark_physics': (55, 80), 
                   'mark_defense': (40, 65), 'mark_dribbling': (75, 95), 'mark_rhythm': (80, 95)},
            'RM': {'mark_velocity': (75, 95), 'mark_pass': (65, 85), 'mark_physics': (55, 80), 
                   'mark_defense': (40, 65), 'mark_dribbling': (75, 95), 'mark_rhythm': (80, 95)},
            'LW': {'mark_velocity': (80, 95), 'mark_pass': (60, 80), 'mark_physics': (50, 75), 
                   'mark_defense': (30, 55), 'mark_dribbling': (80, 95), 'mark_rhythm': (85, 95)},
            'RW': {'mark_velocity': (80, 95), 'mark_pass': (60, 80), 'mark_physics': (50, 75), 
                   'mark_defense': (30, 55), 'mark_dribbling': (80, 95), 'mark_rhythm': (85, 95)},
            'ST': {'mark_velocity': (70, 95), 'mark_pass': (55, 75), 'mark_physics': (65, 90), 
                   'mark_defense': (30, 60), 'mark_dribbling': (70, 90), 'mark_rhythm': (75, 95)},
        }
        
        created_cards = 0
        for i in range(1, 151):
            # Generar nombre único
            first_name = random.choice(player_first_names)
            last_name = random.choice(player_last_names)
            player_name = f'{first_name} {last_name}'
            
            while Card.objects.filter(name=player_name).exists():
                first_name = random.choice(player_first_names)
                last_name = random.choice(player_last_names)
                player_name = f'{first_name} {last_name}'
            
            # Seleccionar posición, nación y liga
            position_id = random.choice(list(positions.keys()))
            position = positions[position_id]
            
            # Seleccionar nación y liga relacionada
            nation_id = random.choice(list(nations.keys()))
            nation = nations[nation_id]
            
            # Buscar una liga de esa nación o usar una aleatoria
            available_leagues = [l for l in leagues.values() if l.nation == nation]
            if available_leagues:
                league = random.choice(available_leagues)
            else:
                league = random.choice(list(leagues.values()))
            
            # Generar estadísticas según la posición
            stats = position_stats[position_id]
            mark_velocity = random.randint(*stats['mark_velocity'])
            mark_pass = random.randint(*stats['mark_pass'])
            mark_physics = random.randint(*stats['mark_physics'])
            mark_defense = random.randint(*stats['mark_defense'])
            mark_dribbling = random.randint(*stats['mark_dribbling'])
            mark_rhythm = random.randint(*stats['mark_rhythm'])
            
            reg_date = date.today() - timedelta(days=random.randint(1, 730))
            
            Card.objects.get_or_create(
                name=player_name,
                defaults={
                    'reg_date': reg_date,
                    'position': position,
                    'nationality': nation,
                    'league': league,
                    'mark_velocity': mark_velocity,
                    'mark_pass': mark_pass,
                    'mark_physics': mark_physics,
                    'mark_defense': mark_defense,
                    'mark_dribbling': mark_dribbling,
                    'mark_rhythm': mark_rhythm,
                }
            )
            created_cards += 1
        
        self.stdout.write(self.style.SUCCESS(f'  ✓ Creadas {created_cards} cartas de jugadores'))

        # Crear 50 equipos
        self.stdout.write('Creando 50 equipos...')
        team_names_base = [
            'Dragones FC', 'Leones United', 'Águilas FC', 'Tigres FC', 'Halcones FC',
            'Toros FC', 'Panteras FC', 'Lobos FC', 'Osos FC', 'Zorros FC',
            'Estrellas FC', 'Rápidos FC', 'Fuerza FC', 'Victoria FC', 'Gloria FC',
            'Campeones FC', 'Invencibles FC', 'Titanes FC', 'Guerreros FC', 'Héroes FC',
            'Real Madrid CF', 'FC Barcelona', 'Atlético Madrid', 'Valencia CF', 'Sevilla FC',
            'Manchester United', 'Liverpool FC', 'Chelsea FC', 'Arsenal FC', 'Manchester City',
            'Bayern Munich', 'Borussia Dortmund', 'PSG', 'Juventus FC', 'AC Milan',
            'Inter Milan', 'Roma FC', 'Napoli FC', 'Lazio FC', 'Fiorentina FC',
            'Benfica FC', 'Porto FC', 'Ajax FC', 'PSV Eindhoven', 'Anderlecht FC',
            'Galatasaray', 'Fenerbahce', 'Olympiakos', 'Celtic FC', 'Rangers FC'
        ]
        
        all_users = list(User.objects.all())
        all_cards = list(Card.objects.all())
        
        # Crear lista de usuarios disponibles (sin equipo asignado)
        available_users = all_users.copy()
        random.shuffle(available_users)
        
        created_teams = 0
        total_team_cards = 0
        
        for i in range(50):
            # Generar nombre único
            base_name = random.choice(team_names_base)
            team_name = f'{base_name} {random.randint(1, 999)}'
            
            while Team.objects.filter(name=team_name).exists():
                team_name = f'{base_name} {random.randint(1000, 9999)}'
            
            # Asignar usuario aleatorio que aún no tenga equipo (relación 1 a 1)
            # 80% de probabilidad de asignar usuario, pero solo si hay disponibles
            user = None
            if available_users and random.random() < 0.8:
                # Buscar un usuario que no tenga equipo asignado
                user = None
                while available_users:
                    candidate = available_users.pop()
                    # Verificar que el usuario no tenga equipo (OneToOneField)
                    if not hasattr(candidate, 'team') or candidate.team is None:
                        user = candidate
                        break
            
            team, created = Team.objects.get_or_create(
                name=team_name,
                defaults={'user': user}
            )
            
            if created:
                created_teams += 1
                
                # Asignar jugadores cumpliendo las restricciones de composición
                # Restricciones: 2-3 porteros, 8-10 defensas, 6-9 centrocampistas, 5-6 delanteros, Total: 23-25
                
                # Definir cantidades aleatorias dentro de los rangos permitidos
                num_porteros = random.randint(2, 3)
                num_defensas = random.randint(8, 10)
                num_centrocampistas = random.randint(6, 9)
                num_delanteros = random.randint(5, 6)
                total_required = num_porteros + num_defensas + num_centrocampistas + num_delanteros
                
                # Ajustar si el total está fuera del rango 23-25
                if total_required < 23:
                    # Agregar jugadores adicionales en las categorías que pueden expandirse
                    deficit = 23 - total_required
                    if num_defensas < 10:
                        add_defensas = min(deficit, 10 - num_defensas)
                        num_defensas += add_defensas
                        deficit -= add_defensas
                    if deficit > 0 and num_centrocampistas < 9:
                        add_centrocampistas = min(deficit, 9 - num_centrocampistas)
                        num_centrocampistas += add_centrocampistas
                        deficit -= add_centrocampistas
                    if deficit > 0 and num_delanteros < 6:
                        add_delanteros = min(deficit, 6 - num_delanteros)
                        num_delanteros += add_delanteros
                        deficit -= add_delanteros
                    if deficit > 0 and num_porteros < 3:
                        add_porteros = min(deficit, 3 - num_porteros)
                        num_porteros += add_porteros
                
                elif total_required > 25:
                    # Reducir jugadores para cumplir el máximo
                    excess = total_required - 25
                    if num_defensas > 8:
                        reduce_defensas = min(excess, num_defensas - 8)
                        num_defensas -= reduce_defensas
                        excess -= reduce_defensas
                    if excess > 0 and num_centrocampistas > 6:
                        reduce_centrocampistas = min(excess, num_centrocampistas - 6)
                        num_centrocampistas -= reduce_centrocampistas
                        excess -= reduce_centrocampistas
                    if excess > 0 and num_delanteros > 5:
                        reduce_delanteros = min(excess, num_delanteros - 5)
                        num_delanteros -= reduce_delanteros
                
                # Separar cartas por categoría
                gk_cards = [c for c in all_cards if c.position.position == 'GK']
                df_cards = [c for c in all_cards if c.position.position in ['CB', 'LB', 'RB']]
                mc_cards = [c for c in all_cards if c.position.position in ['CDM', 'CM', 'CAM', 'LM', 'RM']]
                dl_cards = [c for c in all_cards if c.position.position in ['LW', 'RW', 'ST']]
                
                # Mezclar cada lista
                random.shuffle(gk_cards)
                random.shuffle(df_cards)
                random.shuffle(mc_cards)
                random.shuffle(dl_cards)
                
                players_assigned = 0
                
                # Crear todos los TeamCard sin validar primero (skip_validation=True)
                team_cards_to_create = []
                
                # Preparar porteros
                for card in gk_cards[:num_porteros]:
                    if not TeamCard.objects.filter(team=team, card=card).exists():
                        team_cards_to_create.append(TeamCard(team=team, card=card))
                
                # Preparar defensas
                for card in df_cards[:num_defensas]:
                    if not TeamCard.objects.filter(team=team, card=card).exists():
                        team_cards_to_create.append(TeamCard(team=team, card=card))
                
                # Preparar centrocampistas
                for card in mc_cards[:num_centrocampistas]:
                    if not TeamCard.objects.filter(team=team, card=card).exists():
                        team_cards_to_create.append(TeamCard(team=team, card=card))
                
                # Preparar delanteros
                for card in dl_cards[:num_delanteros]:
                    if not TeamCard.objects.filter(team=team, card=card).exists():
                        team_cards_to_create.append(TeamCard(team=team, card=card))
                
                # Crear todos los TeamCard sin validación (skip_validation=True)
                for tc in team_cards_to_create:
                    tc.save(skip_validation=True)
                    players_assigned += 1
                    total_team_cards += 1
                
                # Ahora validar el equipo completo
                try:
                    # Verificar que el equipo cumple las restricciones
                    team_cards = team.team_cards.all()
                    counts = {
                        'portero': 0,
                        'defensa': 0,
                        'centrocampista': 0,
                        'delantero': 0,
                        'total': team_cards.count()
                    }
                    
                    for tc in team_cards:
                        position_code = tc.card.position.position
                        if position_code == 'GK':
                            counts['portero'] += 1
                        elif position_code in ['CB', 'LB', 'RB']:
                            counts['defensa'] += 1
                        elif position_code in ['CDM', 'CM', 'CAM', 'LM', 'RM']:
                            counts['centrocampista'] += 1
                        elif position_code in ['LW', 'RW', 'ST']:
                            counts['delantero'] += 1
                    
                    # Validar que cumple todas las restricciones
                    if not (2 <= counts['portero'] <= 3 and 
                            8 <= counts['defensa'] <= 10 and 
                            6 <= counts['centrocampista'] <= 9 and 
                            5 <= counts['delantero'] <= 6 and 
                            23 <= counts['total'] <= 25):
                        self.stdout.write(
                            self.style.WARNING(
                                f'  ⚠ Equipo {team_name} no cumple restricciones: '
                                f'GK:{counts["portero"]} DF:{counts["defensa"]} MC:{counts["centrocampista"]} '
                                f'DL:{counts["delantero"]} Total:{counts["total"]}'
                            )
                        )
                except Exception as e:
                    self.stdout.write(self.style.WARNING(f'  ⚠ Error validando equipo {team_name}: {e}'))
                
                if players_assigned > 0:
                    self.stdout.write(
                        f'  ✓ Creado equipo: {team_name} '
                        f'(GK:{num_porteros} DF:{num_defensas} MC:{num_centrocampistas} DL:{num_delanteros} Total:{players_assigned})'
                    )
        
        self.stdout.write(self.style.SUCCESS(f'  ✓ Creados {created_teams} equipos'))
        self.stdout.write(self.style.SUCCESS(f'  ✓ Asignados {total_team_cards} jugadores a equipos'))
        self.stdout.write(self.style.SUCCESS('\n✓ Seeder completado exitosamente!'))
        self.stdout.write(f'\nResumen:')
        self.stdout.write(f'  - Naciones: {Nation.objects.count()}')
        self.stdout.write(f'  - Ligas: {League.objects.count()}')
        self.stdout.write(f'  - Posiciones: {Position.objects.count()}')
        self.stdout.write(f'  - Usuarios: {User.objects.count()}')
        self.stdout.write(f'  - Cartas: {Card.objects.count()}')
        self.stdout.write(f'  - Equipos: {Team.objects.count()}')
        self.stdout.write(f'  - Jugadores en equipos: {TeamCard.objects.count()}')

