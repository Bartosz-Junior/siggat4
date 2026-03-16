import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'siggat4.settings')
django.setup()

from core.models import Policial, ItemPontuacao, Ocorrencia, OcorrenciaItem
from django.utils import timezone

def verify():
    now = timezone.now()
    mes = now.strftime('%m/%Y')
    
    o = Ocorrencia.objects.create(mike='MIKE-TESTE', data_hora=now, mes_ano_referencia=mes)

    p1 = Policial.objects.get(matricula='111111-1')
    p2 = Policial.objects.get(matricula='222222-2')

    o.policiais.add(p1, p2)

    i1 = ItemPontuacao.objects.get(nome='Celular Recuperado') # 5 pts
    i2 = ItemPontuacao.objects.get(nome='Arma Longa Recuperada') # 50 pts

    OcorrenciaItem.objects.create(ocorrencia=o, item=i1, quantidade=2) # 10 pts
    OcorrenciaItem.objects.create(ocorrencia=o, item=i2, quantidade=1) # 50 pts
    # total = 60 pts para cada policial!

    print(f"Total Ocorrencia pontos: {o.pontos_totais} pts")
    print(f"P1 pontos: {p1.get_pontos_mes(mes)} pts")
    print(f"P2 pontos: {p2.get_pontos_mes(mes)} pts")

    assert o.pontos_totais == 60, "Erro no calculo da ocorrencia!"
    assert p1.get_pontos_mes(mes) == 60, "Erro na atribuicao integral do P1"
    assert p2.get_pontos_mes(mes) == 60, "Erro na atribuicao integral do P2"
    
    print("Sucesso! Matemática da pontuação (mensal) testada rigorosamente com sucesso!")
    print("As chaves estrangeiras, model aggregates e data sources estão operando bem!")

if __name__ == '__main__':
    verify()
