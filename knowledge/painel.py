from datetime import timedelta

from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Avg, Count, F, Min, Q
from django.shortcuts import render
from django.utils import timezone

from knowledge import settings
from knowledge.models import Category, Question

PERIODOS = (7, 30, 90)


@staff_member_required
def knowledge_painel(request, template='django_knowledge/painel.html'):
    # período inválido na url volta para 30 dias
    dias = request.GET.get('dias', '30')
    dias = int(dias) if dias in {str(p) for p in PERIODOS} else 30
    inicio = timezone.now() - timedelta(days=dias)

    perguntas = Question.objects.filter(added__gte=inicio)
    media = (
        perguntas.annotate(primeira=Min('responses__added'))
        .filter(primeira__isnull=False)
        .aggregate(media=Avg(F('primeira') - F('added')))['media']
    )

    return render(request, template, {
        'dias': dias,
        'periodos': PERIODOS,
        'total': perguntas.count(),
        'sem_resposta': perguntas.filter(responses__isnull=True).count(),
        'horas_ate_resposta': round(media.total_seconds() / 3600, 1) if media else None,
        'por_status': perguntas.values('status').annotate(total=Count('id')).order_by('status'),
        'categorias': Category.objects.annotate(
            total=Count('question', filter=Q(question__added__gte=inicio)),
        ).order_by('-total')[:5],
        'mais_antigas': Question.objects.filter(responses__isnull=True).order_by('added')[:10],
        'BASE_TEMPLATE': settings.BASE_TEMPLATE,
    })
