from django.contrib import admin
from django.utils.safestring import mark_safe
from django.db.models.deletion import ProtectedError
from django.contrib import messages
from django.utils.html import format_html
from .models import User, Nation, League, Position, Card, Team, TeamCard


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('id', 'nickname', 'mail', 'reg_date')
    search_fields = ('nickname', 'mail')
    list_filter = ('reg_date',)


@admin.register(Nation)
class NationAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


@admin.register(League)
class LeagueAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'nation')
    search_fields = ('name',)
    list_filter = ('nation',)


@admin.register(Position)
class PositionAdmin(admin.ModelAdmin):
    list_display = ('id', 'position', 'meaning', 'type')
    search_fields = ('position', 'meaning')
    list_filter = ('type',)


class DeletedStatusFilter(admin.SimpleListFilter):
    """Custom filter for soft delete status"""
    title = 'Status'
    parameter_name = 'deleted_status'

    def lookups(self, request, model_admin):
        return (
            ('active', 'Active'),
            ('deleted', 'Deleted'),
        )

    def queryset(self, request, queryset):
        if self.value() == 'active':
            return queryset.filter(deleted_at__isnull=True)
        if self.value() == 'deleted':
            return queryset.filter(deleted_at__isnull=False)
        return queryset


class OverallRatingFilter(admin.SimpleListFilter):
    """Custom filter for overall rating ranges"""
    title = 'Overall Rating'
    parameter_name = 'overall_rating'

    def lookups(self, request, model_admin):
        return (
            ('85+', '85+ (Excellent)'),
            ('75-84', '75-84 (Very Good)'),
            ('65-74', '65-74 (Good)'),
            ('<65', '<65 (Below Average)'),
        )

    def queryset(self, request, queryset):
        # Calculate overall rating for each card (depends on position)
        # We need to iterate through cards to get accurate ratings
        if self.value() == '85+':
            filtered_ids = []
            for card in queryset:
                if card.overall_rating >= 85:
                    filtered_ids.append(card.id)
            return queryset.filter(id__in=filtered_ids)
        elif self.value() == '75-84':
            filtered_ids = []
            for card in queryset:
                rating = card.overall_rating
                if 75 <= rating < 85:
                    filtered_ids.append(card.id)
            return queryset.filter(id__in=filtered_ids)
        elif self.value() == '65-74':
            filtered_ids = []
            for card in queryset:
                rating = card.overall_rating
                if 65 <= rating < 75:
                    filtered_ids.append(card.id)
            return queryset.filter(id__in=filtered_ids)
        elif self.value() == '<65':
            filtered_ids = []
            for card in queryset:
                if card.overall_rating < 65:
                    filtered_ids.append(card.id)
            return queryset.filter(id__in=filtered_ids)
        return queryset


@admin.register(Card)
class CardAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'position', 'nationality', 'league', 'overall_rating_display', 'teams_count', 'status_display', 'reg_date')
    search_fields = ('name',)
    list_filter = (DeletedStatusFilter, OverallRatingFilter, 'position', 'nationality', 'league', 'reg_date')
    readonly_fields = ('overall_rating_display', 'teams_info', 'deleted_at')
    actions = ['soft_delete_cards', 'restore_cards']
    fieldsets = (
        ('Información básica', {
            'fields': ('name', 'reg_date', 'position', 'nationality', 'league', 'deleted_at')
        }),
        ('Estadísticas', {
            'fields': ('mark_velocity', 'mark_pass', 'mark_physics', 'mark_defense', 'mark_dribbling', 'mark_rhythm')
        }),
        ('Nota General', {
            'fields': ('overall_rating_display',),
            'description': 'Nota calculada usando media ponderada según la posición del jugador.'
        }),
        ('Equipos', {
            'fields': ('teams_info',),
            'description': 'Información sobre los equipos en los que está este jugador.'
        }),
    )
    
    def get_queryset(self, request):
        """Sobrescribe para mostrar todas las cartas (activas y eliminadas) en el admin"""
        return Card.all_objects.get_queryset()
    
    def status_display(self, obj):
        """Display the card status (active or deleted)"""
        if obj.is_deleted:
            timestamp = obj.deleted_at.strftime('%d/%m/%Y %H:%M') if obj.deleted_at else ''
            if timestamp:
                return format_html(
                    '<div style="color: red; font-weight: bold;">Deleted</div>'
                    '<div style="color: #666; font-size: 11px; margin-top: 2px;">{}</div>',
                    timestamp
                )
            return format_html('<span style="color: red; font-weight: bold;">Deleted</span>')
        return format_html('<span style="color: green; font-weight: bold;">Active</span>')
    status_display.short_description = 'Status'
    
    def soft_delete_cards(self, request, queryset):
        """Soft delete selected cards"""
        active_cards = queryset.filter(deleted_at__isnull=True)
        count = active_cards.count()
        for card in active_cards:
            card.soft_delete()
        self.message_user(request, f'{count} card(s) soft deleted successfully.', messages.SUCCESS)
    soft_delete_cards.short_description = 'Delete selected cards (soft delete)'
    
    def restore_cards(self, request, queryset):
        """Restore previously soft deleted cards"""
        deleted_cards = queryset.filter(deleted_at__isnull=False)
        count = deleted_cards.count()
        for card in deleted_cards:
            card.restore()
        self.message_user(request, f'{count} card(s) restored successfully.', messages.SUCCESS)
    restore_cards.short_description = 'Restore selected cards'
    
    def overall_rating_display(self, obj):
        """Display the calculated overall rating"""
        if obj.pk:
            rating = obj.overall_rating
            # Color based on rating
            if rating >= 85:
                color = 'green'
            elif rating >= 75:
                color = 'blue'
            elif rating >= 65:
                color = 'orange'
            else:
                color = 'red'
            return mark_safe(f'<span style="color: {color}; font-weight: bold;">{rating}</span>')
        return '-'
    overall_rating_display.short_description = 'Overall Rating'
    
    def teams_count(self, obj):
        """Muestra el número de equipos en los que está el jugador"""
        if obj.pk:
            count = obj.team_cards.count()
            if count > 0:
                return mark_safe(f'<span style="color: orange; font-weight: bold;">{count} teams</span>')
            return '0 teams'
        return '-'
    teams_count.short_description = 'Teams'
    
    def teams_info(self, obj):
        """Muestra información detallada de los equipos"""
        if obj.pk:
            team_cards = obj.team_cards.all()
            if team_cards.exists():
                teams_list = []
                for tc in team_cards:
                    teams_list.append(f'<li>{tc.team.name}</li>')
                return mark_safe(
                    f'<p><strong>This player belongs to {team_cards.count()} team(s):</strong></p>'
                    f'<ul>{"".join(teams_list)}</ul>'
                    f'<p style="color: red; font-weight: bold;">You cannot delete this player while it is linked to any team.</p>'
                    f'<p>Remove the player from every team in the "Team Cards" section first.</p>'
                )
            return mark_safe('<p style="color: green;">This player is not assigned to any team. It can be deleted safely.</p>')
        return '-'
    teams_info.short_description = 'Team details'
    
    def delete_model(self, request, obj):
        """Sobrescribe el método de eliminación para mostrar un mensaje más claro"""
        try:
            super().delete_model(request, obj)
        except ProtectedError as e:
            # Obtener los equipos que protegen esta carta
            teams = obj.team_cards.values_list('team__name', flat=True)
            teams_str = ', '.join(teams)
            messages.error(
                request,
                f'No se puede eliminar el jugador "{obj.name}" porque está en los siguientes equipos: {teams_str}. '
                f'Primero debe eliminar el jugador de todos los equipos desde la sección "Team Cards".'
            )
            raise
    
    def delete_queryset(self, request, queryset):
        """Sobrescribe para eliminar múltiples objetos"""
        try:
            super().delete_queryset(request, queryset)
        except ProtectedError as e:
            # Encontrar qué objetos tienen problemas
            protected_objects = []
            for obj in queryset:
                if obj.team_cards.exists():
                    teams = obj.team_cards.values_list('team__name', flat=True)
                    teams_str = ', '.join(teams)
                    protected_objects.append(f'"{obj.name}" (equipos: {teams_str})')
            
            if protected_objects:
                messages.error(
                    request,
                    f'No se pueden eliminar los siguientes jugadores porque están en equipos: {", ".join(protected_objects)}. '
                    f'Primero debe eliminar estos jugadores de todos los equipos desde la sección "Team Cards".'
                )
            raise


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'user')
    search_fields = ('name',)
    list_filter = ('user',)


@admin.register(TeamCard)
class TeamCardAdmin(admin.ModelAdmin):
    list_display = ('id', 'team', 'card', 'position_display', 'team_composition_status')
    search_fields = ('team__name', 'card__name')
    list_filter = ('team', 'card__position')
    
    def position_display(self, obj):
        """Muestra la posición del jugador"""
        if obj.card:
            return f"{obj.card.position.position} - {obj.card.position.meaning}"
        return '-'
    position_display.short_description = 'Posición'
    
    def team_composition_status(self, obj):
        """Muestra el estado de la composición del equipo"""
        if obj.team:
            # Contar jugadores por categoría
            team_cards = obj.team.team_cards.all()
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
            
            # Verificar si cumple todas las restricciones
            valid = (
                2 <= counts['portero'] <= 3 and
                8 <= counts['defensa'] <= 10 and
                6 <= counts['centrocampista'] <= 9 and
                5 <= counts['delantero'] <= 6 and
                23 <= counts['total'] <= 25
            )
            
            if valid:
                color = 'green'
                status_label = 'Valid'
            else:
                color = 'orange'
                status_label = 'Check limits'
            
            return mark_safe(
                f'<span style="color: {color}; font-weight: bold;">{status_label} '
                f'GK:{counts["portero"]} DF:{counts["defensa"]} MC:{counts["centrocampista"]} DL:{counts["delantero"]} '
                f'Total:{counts["total"]}</span>'
            )
        return '-'
    team_composition_status.short_description = 'Composición'
    
    def get_form(self, request, obj=None, **kwargs):
        """Personaliza el formulario para mostrar información de validación"""
        form = super().get_form(request, obj, **kwargs)
        
        # Agregar ayuda contextual
        if obj and obj.team:
            help_text = self._get_composition_help_text(obj.team)
            form.base_fields['card'].help_text = help_text
        
        return form
    
    def _get_composition_help_text(self, team):
        """Genera texto de ayuda con la composición actual del equipo"""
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
        
        return (
            f'Composición actual: Porteros: {counts["portero"]}/2-3, '
            f'Defensas: {counts["defensa"]}/8-10, '
            f'Centrocampistas: {counts["centrocampista"]}/6-9, '
            f'Delanteros: {counts["delantero"]}/5-6, '
            f'Total: {counts["total"]}/23-25'
        )
