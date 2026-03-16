from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    
    # Auth
    path('login/', auth_views.LoginView.as_view(template_name='core/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    
    # Parâmetros
    path('parametros/', views.parametros_index, name='parametros_index'),
    path('policiais/', views.policiais_list, name='policiais_list'),
    path('itens/', views.itens_list, name='itens_list'),
    
    # Ocorrências
    path('ocorrencias/', views.ocorrencias_list, name='ocorrencias_list'),
    path('ocorrencias/nova/', views.ocorrencia_create, name='ocorrencia_create'),
    path('ocorrencias/<int:pk>/', views.ocorrencia_detail, name='ocorrencia_detail'),
    path('api/buscar_policial/', views.buscar_policial, name='buscar_policial'),
    
    # Relatórios
    path('ranking/', views.ranking_view, name='ranking_view'),
]
