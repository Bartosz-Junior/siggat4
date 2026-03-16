from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse, HttpResponse
from .models import Policial, ItemPontuacao, Ocorrencia, OcorrenciaItem, OcorrenciaPolicial
import io
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment

# For PDF export
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER

@login_required
def dashboard(request):
    mes_atual = timezone.now().strftime('%m/%Y')
    total_ocorrencias = Ocorrencia.objects.filter(mes_ano_referencia=mes_atual).count()
    total_efetivo = Policial.objects.count()
    
    # top 30 policiais
    ranking_policiais = []
    for p in Policial.objects.all():
        pts = p.get_pontos_mes(mes_atual)
        if pts > 0:
            ranking_policiais.append({'policial': p, 'pontos': pts})
            
    ranking_policiais.sort(key=lambda x: x['pontos'], reverse=True)
    top_30 = ranking_policiais[:30]

    context = {
        'mes_atual': mes_atual,
        'total_ocorrencias': total_ocorrencias,
        'total_efetivo': total_efetivo,
        'top_30': top_30,
    }
    return render(request, 'core/dashboard.html', context)

@login_required
def ocorrencia_detail(request, pk):
    ocorrencia = get_object_or_404(Ocorrencia, pk=pk)
    return render(request, 'core/ocorrencia_detail.html', {'ocorrencia': ocorrencia})


@login_required
def parametros_index(request):
    return render(request, 'core/parametros_index.html')


@login_required
def policiais_list(request):
    policiais = Policial.objects.all()
    return render(request, 'core/policiais_list.html', {'policiais': policiais})


@login_required
def itens_list(request):
    itens = ItemPontuacao.objects.all()
    return render(request, 'core/itens_list.html', {'itens': itens})


@login_required
def ocorrencias_list(request):
    ocorrencias = Ocorrencia.objects.all()
    return render(request, 'core/ocorrencias_list.html', {'ocorrencias': ocorrencias})


@login_required
def ocorrencia_create(request):
    itens = ItemPontuacao.objects.all()
    
    if request.method == 'POST':
        mike = request.POST.get('mike')
        data_hora = request.POST.get('data_hora')
        mes_referencia = request.POST.get('mes_referencia')
        quantidade_guarnicoes = request.POST.get('quantidade_guarnicoes', 1)
        local_mvi = request.POST.get('local_mvi') == 'on'
        
        matriculas = request.POST.getlist('matriculas[]')
        it_ids = request.POST.getlist('item_ids[]')
        it_qtds = request.POST.getlist('item_qtds[]')
        
        # Who is the driver? (List of matriculas that have condutor checked)
        condutores = request.POST.getlist('condutores[]')
        
        if not mike or not data_hora or not mes_referencia:
            messages.error(request, 'Preencha os dados básicos da ocorrência.')
            return redirect('ocorrencia_create')
            
        try:
            ocorrencia = Ocorrencia.objects.create(
                mike=mike,
                data_hora=data_hora,
                mes_ano_referencia=mes_referencia,
                quantidade_guarnicoes=int(quantidade_guarnicoes),
                local_mvi=local_mvi
            )
            
            # Adicionar Policiais via through model OcorrenciaPolicial
            for mat in matriculas:
                try:
                    p = Policial.objects.get(matricula=mat)
                    is_condutor = mat in condutores
                    OcorrenciaPolicial.objects.create(
                        ocorrencia=ocorrencia,
                        policial=p,
                        is_condutor=is_condutor
                    )
                except Policial.DoesNotExist:
                    pass
            
            # Adicionar Itens
            for item_id, qtd in zip(it_ids, it_qtds):
                try:
                    Item = ItemPontuacao.objects.get(id=item_id)
                    OcorrenciaItem.objects.create(
                        ocorrencia=ocorrencia,
                        item=Item,
                        quantidade=int(qtd)
                    )
                except (ItemPontuacao.DoesNotExist, ValueError):
                    pass
            
            messages.success(request, f'Ocorrência MIKE {mike} registrada com sucesso!')
            return redirect('ocorrencias_list')
            
        except Exception as e:
            messages.error(request, f'Erro ao salvar: {str(e)}')
            return redirect('ocorrencia_create')

    return render(request, 'core/ocorrencia_create.html', {'itens': itens})

@login_required
def buscar_policial(request):
    matricula = request.GET.get('matricula')
    if not matricula:
        return JsonResponse({'erro': 'Matrícula não informada'}, status=400)
        
    try:
        p = Policial.objects.get(matricula=matricula)
        return JsonResponse({
            'encontrado': True,
            'nome': p.nome,
            'patente': p.get_patente_display(),
            'matricula': p.matricula
        })
    except Policial.DoesNotExist:
        return JsonResponse({'encontrado': False}, status=404)


@login_required
def ranking_view(request):
    mes_atual = timezone.now().strftime('%m/%Y')
    mes_selecionado = request.GET.get('mes', mes_atual)
    export_format = request.GET.get('export', None)
    
    ranking = []
    for p in Policial.objects.all():
        pts = p.get_pontos_mes(mes_selecionado)
        if pts > 0:
            ranking.append({'policial': p, 'pontos': pts})
            
    ranking.sort(key=lambda x: x['pontos'], reverse=True)
    
    if export_format == 'excel':
        return export_ranking_excel(ranking, mes_selecionado)
    elif export_format == 'pdf':
        return export_ranking_pdf(ranking, mes_selecionado)
    
    context = {
        'ranking': ranking,
        'mes_selecionado': mes_selecionado,
    }
    return render(request, 'core/ranking.html', context)


def export_ranking_excel(ranking, mes_selecionado):
    wb = Workbook()
    ws = wb.active
    ws.title = f"Ranking {mes_selecionado.replace('/', '-')}"
    
    # Header
    headers = ["Posição", "Matrícula", "Patente", "Nome", "Pontuação Total"]
    ws.append(headers)
    
    # Style header
    for cell in ws[1]:
        cell.font = Font(bold=True)
        cell.fill = PatternFill(start_color="DDDDDD", end_color="DDDDDD", fill_type="solid")

    for idx, item in enumerate(ranking, 1):
        policial = item['policial']
        pontos = float(item['pontos'])
        ws.append([idx, policial.matricula, policial.patente, policial.nome, round(pontos, 2)])
        
        # Colorize row
        row_num = idx + 1
        if pontos >= 850:
            fill = PatternFill(start_color="C3E6CB", end_color="C3E6CB", fill_type="solid") # Green
        elif pontos >= 450:
            fill = PatternFill(start_color="FFEEBA", end_color="FFEEBA", fill_type="solid") # Yellow
        else:
            fill = PatternFill(start_color="F5C6CB", end_color="F5C6CB", fill_type="solid") # Red
            
        for col_num in range(1, 6):
            ws.cell(row=row_num, column=col_num).fill = fill

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename=Ranking_{mes_selecionado.replace("/", "_")}.xlsx'
    wb.save(response)
    return response


def export_ranking_pdf(ranking, mes_selecionado):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('TitleCentered', parent=styles['Heading1'], alignment=TA_CENTER)
    
    elements.append(Paragraph(f"Ranking Mensal - {mes_selecionado}", title_style))
    elements.append(Spacer(1, 0.2 * inch))
    
    data = [["Posição", "Matrícula", "Patente", "Nome", "Pontos"]]
    
    for idx, item in enumerate(ranking, 1):
        p = item['policial']
        data.append([str(idx), str(p.matricula), str(p.patente), str(p.nome), f"{item['pontos']:.1f}"])
        
    table = Table(data, colWidths=[60, 80, 80, 180, 80])
    
    # Basic Style
    table_style = TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ])
    
    # Add row colors
    for idx, item in enumerate(ranking, 1):
        pts = item['pontos']
        if pts >= 850:
            bg_color = colors.lightgreen
        elif pts >= 450:
            bg_color = colors.khaki
        else:
            bg_color = colors.lightpink
        table_style.add('BACKGROUND', (0, idx), (-1, idx), bg_color)
        
    table.setStyle(table_style)
    elements.append(table)
    
    doc.build(elements)
    
    pdf = buffer.getvalue()
    buffer.close()
    
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="Ranking_{mes_selecionado.replace("/", "_")}.pdf"'
    response.write(pdf)
    return response

