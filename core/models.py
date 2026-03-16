from django.db import models

class Policial(models.Model):
    PATENTES_CHOICES = [
        ('SD', 'Soldado'),
        ('CB', 'Cabo'),
        ('SGT', 'Sargento'),
        ('SUB_TEN', 'Subtenente'),
        ('TEN', 'Tenente'),
        ('CAP', 'Capitão'),
        ('MAJ', 'Major'),
        ('CEL', 'Coronel'),
    ]

    matricula = models.CharField('Matrícula', max_length=20, unique=True)
    nome = models.CharField('Nome Completo', max_length=150)
    patente = models.CharField('Posto/Graduação', max_length=10, choices=PATENTES_CHOICES, default='SD')
    
    class Meta:
        verbose_name = 'Policial (Pecúlio)'
        verbose_name_plural = 'Policiais (Pecúlio)'
        ordering = ['nome']

    def __str__(self):
        return f"{self.patente} {self.nome} ({self.matricula})"

    def get_pontos_mes(self, mes_ano):
        """
        Retorna a pontuação total deste policial para um determinado mês/ano.
        Leva em consideração:
        - Quantidade e pontos dos itens
        - Acréscimo de 20% para toda a equipe se local_mvi for True
        - Acréscimo de 20% adicional se o policial for o condutor na ocorrência
        """
        from .models import OcorrenciaPolicial, OcorrenciaItem
        
        # Obter todas as participações do policial no mês/ano
        participacoes = OcorrenciaPolicial.objects.filter(
            policial=self,
            ocorrencia__mes_ano_referencia=mes_ano
        ).select_related('ocorrencia')
        
        total_pontos = 0
        
        for participacao in participacoes:
            oc = participacao.ocorrencia
            
            # Somar os pontos dos itens daquela ocorrência
            # Já que OcorrenciaItem tem os itens
            pontos_itens = 0
            for oc_item in oc.itens.all():
                pontos_itens += oc_item.quantidade * oc_item.item.pontos_por_unidade
                
            # Aplicar multiplicadores
            multiplicador = 1.0
            
            # 20% se foi MVI
            if oc.local_mvi:
                multiplicador += 0.2
                
            # 20% se for condutor
            if participacao.is_condutor:
                multiplicador += 0.2
                
            total_pontos += pontos_itens * multiplicador
            
        return total_pontos

class ItemPontuacao(models.Model):
    nome = models.CharField('Nome do Item/Crime', max_length=100, unique=True)
    pontos_por_unidade = models.IntegerField('Pontos por Unidade', help_text="Ex: Cada apreensão vale X pontos")
    
    class Meta:
        verbose_name = 'Item de Pontuação'
        verbose_name_plural = 'Itens de Pontuação'
        ordering = ['nome']

    def __str__(self):
        return f"{self.nome} - {self.pontos_por_unidade} pts"


class Ocorrencia(models.Model):
    mike = models.CharField('Número da Ocorrência (MIKE)', max_length=50, unique=True)
    data_hora = models.DateTimeField('Data e Hora')
    mes_ano_referencia = models.CharField('Mês de Referência', max_length=7, help_text='Formato MM/YYYY', db_index=True)
    policiais = models.ManyToManyField(Policial, through='OcorrenciaPolicial', related_name='ocorrencias', verbose_name='Efetivo Policial (Pecúlio)')
    quantidade_guarnicoes = models.PositiveIntegerField('Quantidades de Guarnições', default=1)
    local_mvi = models.BooleanField('Local de MVI', default=False)
    registrada_em = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Ocorrência'
        verbose_name_plural = 'Ocorrências'
        ordering = ['-data_hora']

    def __str__(self):
        return f"MIKE: {self.mike} ({self.mes_ano_referencia})"
        
    @property
    def pontos_totais(self):
        """Calcula o total de pontos da ocorrência"""
        total = 0
        for item in self.itens.all():
            total += item.quantidade * item.item.pontos_por_unidade
        return total


class OcorrenciaPolicial(models.Model):
    ocorrencia = models.ForeignKey(Ocorrencia, on_delete=models.CASCADE)
    policial = models.ForeignKey(Policial, on_delete=models.CASCADE)
    is_condutor = models.BooleanField('É o Condutor?', default=False)

    class Meta:
        verbose_name = 'Policial na Ocorrência'
        verbose_name_plural = 'Policiais na Ocorrência'
        unique_together = ['ocorrencia', 'policial']

    def __str__(self):
        return f"{self.policial.nome} em {self.ocorrencia.mike} (Condutor: {self.is_condutor})"


class OcorrenciaItem(models.Model):
    ocorrencia = models.ForeignKey(Ocorrencia, on_delete=models.CASCADE, related_name='itens')
    item = models.ForeignKey(ItemPontuacao, on_delete=models.RESTRICT, related_name='ocorrencias')
    quantidade = models.PositiveIntegerField('Quantidade', default=1)
    
    class Meta:
        verbose_name = 'Item da Ocorrência'
        verbose_name_plural = 'Itens da Ocorrência'
        unique_together = ['ocorrencia', 'item']

    def __str__(self):
        return f"{self.quantidade}x {self.item.nome} em {self.ocorrencia.mike}"
