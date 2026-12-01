""" testes da página de resultados da busca (list.html)
cobrem três bugs herdados do legado: contagem vazia no título,
total de páginas vazio e formulário de pergunta que nunca aparecia """

import pytest
from django.urls import reverse

from knowledge.models import Question

pytestmark = pytest.mark.django_db


@pytest.fixture
def perguntas_publicas(joe):
    # duas perguntas públicas com a palavra relogio
    for titulo in ('Meu relogio parou', 'Relogio atrasado'):
        Question.objects.create(user=joe, title=titulo, body='texto', status='public')


def buscar(client, termo):
    return client.get(reverse('knowledge_list') + f'?title={termo}').content.decode()


def test_busca_mostra_quantidade_de_resultados(client, perguntas_publicas):
    html = buscar(client, 'relogio')
    assert 'Showing 2 results for <em>relogio</em>' in html


def test_busca_sem_resultado_mostra_zero(client):
    html = buscar(client, 'inexistente')
    assert 'Showing 0 results for <em>inexistente</em>' in html


def test_busca_mostra_total_de_paginas(client, perguntas_publicas):
    html = buscar(client, 'relogio')
    assert 'page 1 of 1' in html


def test_busca_com_poucos_resultados_mostra_formulario(client, joe):
    # usuário logado sem resultado deve ver o formulário já com o título preenchido
    client.force_login(joe)
    html = buscar(client, 'inexistente')
    assert 'Ask a Question' in html
    assert 'value="inexistente"' in html


def test_busca_anonima_nao_mostra_formulario(client):
    # anônimo só pergunta com KNOWLEDGE_ALLOW_ANONYMOUS ligado (padrão desligado)
    html = buscar(client, 'inexistente')
    assert 'Ask a Question' not in html
