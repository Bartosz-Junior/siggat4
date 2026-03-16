from django.contrib import admin
from .models import Policial, ItemPontuacao, Ocorrencia, OcorrenciaItem

@admin.register(Policial)
class PolicialAdmin(admin.ModelAdmin):
    list_display = ('matricula', 'patente', 'nome')
    search_fields = ('matricula', 'nome')
    list_filter = ('patente',)

@admin.register(ItemPontuacao)
class ItemPontuacaoAdmin(admin.ModelAdmin):
    list_display = ('nome', 'pontos_por_unidade')
    search_fields = ('nome',)

class OcorrenciaItemInline(admin.TabularInline):
    model = OcorrenciaItem
    extra = 1

class OcorrenciaPolicialInline(admin.TabularInline):
    model = Ocorrencia.policiais.through
    extra = 1

@admin.register(Ocorrencia)
class OcorrenciaAdmin(admin.ModelAdmin):
    list_display = ('mike', 'data_hora', 'mes_ano_referencia', 'registrada_em')
    search_fields = ('mike', 'mes_ano_referencia')
    list_filter = ('mes_ano_referencia', 'data_hora')
    inlines = [OcorrenciaPolicialInline, OcorrenciaItemInline]

