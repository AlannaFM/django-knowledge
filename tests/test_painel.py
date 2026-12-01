from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone

from knowledge.models import Question, Response

pytestmark = pytest.mark.django_db


def test_painel_anonimo_redireciona_para_login_admin(client):
    url = reverse('knowledge_painel')
    resp = client.get(url)

    assert resp.status_code == 302
    assert '/admin/login/' in resp.url


def test_painel_usuario_comum_redireciona_para_login_admin(client, joe):
    client.force_login(joe)
    url = reverse('knowledge_painel')
    resp = client.get(url)

    assert resp.status_code == 302
    assert '/admin/login/' in resp.url


def test_painel_staff_recebe_200_e_template_correto(client, staff_user):
    client.force_login(staff_user)
    resp = client.get(reverse('knowledge_painel'))

    assert resp.status_code == 200
    assert 'django_knowledge/painel.html' in [t.name for t in resp.templates]


def test_painel_contagem_total_e_sem_resposta(client, joe, staff_user):
    q1 = Question.objects.create(user=joe, title='Pergunta 1', body='Corpo 1')
    Question.objects.create(user=joe, title='Pergunta 2', body='Corpo 2')
    Response.objects.create(question=q1, user=staff_user, body='Resposta 1')

    client.force_login(staff_user)
    resp = client.get(reverse('knowledge_painel'))

    assert resp.status_code == 200
    assert resp.context['total'] == 2
    assert resp.context['sem_resposta'] == 1


def test_painel_sem_respostas_mostra_sem_dados(client, joe, staff_user):
    Question.objects.create(user=joe, title='Sem resposta', body='Corpo')

    client.force_login(staff_user)
    resp = client.get(reverse('knowledge_painel'))

    assert resp.status_code == 200
    assert resp.context['horas_ate_resposta'] is None
    assert 'sem dados' in resp.content.decode('utf-8')


def test_painel_ignora_pergunta_fora_do_periodo(client, joe, staff_user):
    antiga = Question.objects.create(user=joe, title='Antiga', body='Corpo antigo')
    Question.objects.create(user=joe, title='Recente', body='Corpo recente')

    # auto_now_add ignora valor passado no create; atualiza via QuerySet
    Question.objects.filter(pk=antiga.pk).update(
        added=timezone.now() - timedelta(days=40)
    )

    client.force_login(staff_user)
    resp = client.get(reverse('knowledge_painel') + '?dias=30')

    assert resp.status_code == 200
    assert resp.context['total'] == 1
    assert resp.context['sem_resposta'] == 1


def test_painel_dias_invalido_cai_para_30(client, staff_user):
    client.force_login(staff_user)
    resp = client.get(reverse('knowledge_painel') + '?dias=abc')

    assert resp.status_code == 200
    assert resp.context['dias'] == 30


def test_sidebar_mostra_link_painel_apenas_para_staff(client, joe, staff_user):
    index_url = reverse('knowledge_index')
    painel_url = reverse('knowledge_painel')

    client.force_login(joe)
    resp_comum = client.get(index_url)
    assert painel_url not in resp_comum.content.decode('utf-8')

    client.force_login(staff_user)
    resp_staff = client.get(index_url)
    assert painel_url in resp_staff.content.decode('utf-8')
