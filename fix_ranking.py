import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'siggat4.settings')
django.setup()

from core.models import Ocorrencia, Policial, OcorrenciaPolicial

ocorrencias = Ocorrencia.objects.all()
policial = Policial.objects.first()

if policial and ocorrencias.exists():
    for oc in ocorrencias:
        if not oc.ocorrenciapolicial_set.exists():
            OcorrenciaPolicial.objects.create(
                ocorrencia=oc,
                policial=policial,
                is_condutor=False
            )
    print(f"Todas as {ocorrencias.count()} ocorrências antigas foram vinculadas ao policial {policial.nome} para teste de ranking.")
else:
    print("Sem ocorrências ou policiais.")
