import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'siggat4.settings')
django.setup()

from django.contrib.auth.models import User
from core.models import Policial, ItemPontuacao

def seed():
    if not User.objects.filter(username='admin').exists():
        User.objects.create_superuser('admin', 'admin@example.com', 'admin')
        print("Superuser admin / admin created!")

    # Populate Items
    itens_padrao = [
        ('Arma Longa Recuperada', 50),
        ('Revólver Apreendido', 20),
        ('Pistola Apreendida', 30),
        ('Celular Recuperado', 5),
        ('Moto Recuperada', 15),
        ('Carro Recuperado', 25),
        ('Munição', 1),
        ('Maconha (porção)', 2),
        ('Crack (pedra)', 3),
        ('Cocaína (pino)', 4),
        ('Encaminhamento à DP', 2),
        ('APFD/AFAAI', 10),
        ('TCO/BOC/IP', 5),
        ('Mandado Cumprido', 15),
    ]
    for nome, pts in itens_padrao:
        ItemPontuacao.objects.get_or_create(nome=nome, defaults={'pontos_por_unidade': pts})
    
    # Populate Police (Peculio)
    policiais_padrao = [
        ('111111-1', 'Breno de Almeida', 'SD'),
        ('222222-2', 'Carlos Silva', 'CB'),
        ('333333-3', 'João Marcos', 'SGT'),
        ('444444-4', 'Henrique Farias', 'TEN'),
    ]
    for mat, nome, pat in policiais_padrao:
        Policial.objects.get_or_create(matricula=mat, defaults={'nome': nome, 'patente': pat})
    
    print("Dados inseridos com sucesso!")

if __name__ == '__main__':
    seed()
