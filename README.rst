django-knowledge (fork modernizado)
===================================

.. image:: https://github.com/AlannaFM/django-knowledge/actions/workflows/ci.yml/badge.svg?branch=develop
   :target: https://github.com/AlannaFM/django-knowledge/actions/workflows/ci.yml
   :alt: CI

Fork do `django-knowledge <https://github.com/zapier/django-knowledge>`_, um app
Django de base de conhecimento e central de suporte criado pela Zapier e
descontinuado pelos autores originais. Este fork foi desenvolvido no projeto
**Evolução e Modernização de um Sistema Legado**, do curso de Engenharia de
Software da UCSal (2026.2), e atualiza o sistema para Python 3 e Django 5.2.


O que o sistema faz
-------------------

- Transforma perguntas de suporte em uma **base de conhecimento** pesquisável.
- Quando a busca encontra poucos resultados, oferece o formulário de
  **nova pergunta** já com o título preenchido.
- Controla **quem vê o quê** em cada pergunta e resposta: *pública* (todos),
  *privada* (autor e equipe) ou *interna* (só a equipe).
- Organiza perguntas em **categorias**.
- Dá à equipe **controles de moderação** na própria página e no admin do Django.
- Oferece à equipe um **painel de suporte** com métricas do atendimento.
- Permite **perguntas anônimas** (opcional) ou exige conta de usuário.
- Pode **avisar por e-mail** quando uma pergunta recebe resposta.


O que este fork modernizou
--------------------------

============================  ==========================================  ==========================================
Área                          Antes (legado)                              Depois (fork)
============================  ==========================================  ==========================================
Python e Django               Python 2, Django 1.x                        Python 3.11+, Django 5.2
Models, forms, views e URLs   APIs removidas do Django                    refatorados para as APIs atuais
Testes                        suíte legada que não roda mais              135 testes com pytest, cobertura de 99%
Segurança do Markdown         links ``javascript:`` executavam            HTML limpo com ``nh3`` (correção de XSS)
Configuração                  ``SECRET_KEY`` e ``DEBUG`` fixos no código  lidos do ambiente (arquivo ``.env``)
Empacotamento                 ``setup.py`` com ``distutils``              ``pyproject.toml``
Integração contínua           nenhuma                                     GitHub Actions rodando os testes
CSS                           não carregava nas páginas internas          carregado com a tag ``{% static %}``
Página de busca               contagem, paginação e formulário vazios     corrigidos e cobertos por testes
Visual                        botão de enviar e lateral sem estilo        botão no padrão do Search, lateral limpa
Painel da equipe              não existia                                 ``/knowledge/painel/`` com métricas
============================  ==========================================  ==========================================

O painel mostra, para os últimos 7, 30 ou 90 dias: total de perguntas,
perguntas sem resposta, tempo médio até a primeira resposta, perguntas por
status, categorias com mais demanda e as perguntas sem resposta mais antigas.


Telas
-----

Página inicial, com as perguntas mais recentes e as categorias:

.. image:: docs/images/fork-inicio.png
   :alt: página inicial com a lista de perguntas

Pergunta com resposta aceita, Markdown renderizado e controles de moderação:

.. image:: docs/images/fork-thread.png
   :alt: pergunta com resposta aceita e barra de moderação

Busca sem resultado, oferecendo o formulário com o título já preenchido:

.. image:: docs/images/fork-busca.png
   :alt: busca sem resultado com o formulário de nova pergunta

Painel do suporte, visível só para a equipe:

.. image:: docs/images/fork-painel.png
   :alt: painel com métricas do suporte


Como rodar localmente
---------------------

Pré-requisitos: Python 3.11 ou mais recente e Git.

1. Clone o repositório e entre na pasta::

    git clone https://github.com/AlannaFM/django-knowledge.git
    cd django-knowledge

2. Crie e ative um ambiente virtual (comandos do PowerShell, no Windows)::

    python -m venv venv
    venv\Scripts\Activate.ps1

   No Linux ou macOS, ative com ``source venv/bin/activate``.

3. Instale as dependências::

    python -m pip install -r requirements-dev.txt

4. Crie o arquivo ``.env`` a partir do exemplo e preencha a chave::

    Copy-Item .env.example .env
    python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"

   Cole a chave impressa em ``DJANGO_SECRET_KEY``, dentro do ``.env``. No Linux
   ou macOS, use ``cp .env.example .env``.

5. Prepare o banco e crie um usuário administrador::

    python manage.py migrate
    python manage.py createsuperuser

6. Suba o servidor::

    python manage.py runserver

7. Entre em http://127.0.0.1:8000/admin/ com o usuário criado e depois abra
   http://127.0.0.1:8000/knowledge/. O painel da equipe fica em
   http://127.0.0.1:8000/knowledge/painel/.


Rodando os testes
-----------------

::

    pytest
    pytest --cov=knowledge

O segundo comando mostra a cobertura de testes por arquivo.


Configuração
------------

Variáveis do arquivo ``.env`` (veja o ``.env.example``):

=========================  ===============================================  ================
Variável                   Para que serve                                   Padrão
=========================  ===============================================  ================
``DJANGO_SECRET_KEY``      chave usada para assinar sessões e cookies       obrigatória
``DJANGO_DEBUG``           páginas de erro detalhadas (só desenvolvimento)  ``False``
``DJANGO_ALLOWED_HOSTS``   endereços aceitos, separados por vírgula         vazio
=========================  ===============================================  ================

Opções do app, definidas no ``settings.py`` do projeto que usa o
django-knowledge:

==================================  =====================================================  =========
Opção                               Para que serve                                         Padrão
==================================  =====================================================  =========
``KNOWLEDGE_LOGIN_REQUIRED``        exige login para ver a base de conhecimento            ``False``
``KNOWLEDGE_ALLOW_ANONYMOUS``       permite perguntas e respostas sem conta                ``False``
``KNOWLEDGE_AUTO_PUBLICIZE``        publica novas perguntas automaticamente                ``False``
``KNOWLEDGE_FREE_RESPONSE``         permite que qualquer usuário responda                  ``True``
``KNOWLEDGE_ALERTS``                envia e-mail quando há resposta nova                   ``False``
``KNOWLEDGE_SLUG_URLS``             inclui o título da pergunta na URL                     ``True``
``KNOWLEDGE_BASE_TEMPLATE``         template base usado pelas páginas do app               ``django_knowledge/base.html``
==================================  =====================================================  =========


Como contribuir
---------------

- Crie uma branch a partir da ``develop`` (``fix/...``, ``feature/...``,
  ``chore/...`` ou ``docs/...``).
- Nunca faça commit direto na ``develop``: todas as mudanças entram por pull
  request, revisado por outro integrante.
- Antes de abrir o pull request, rode ``python manage.py check`` e ``pytest``.
- Na descrição do pull request, explique o que mudou, mostre o antes e depois e
  diga como testar.


Trabalhos futuros
-----------------

- Busca full-text com PostgreSQL, ordenada por relevância.
- Votos nas respostas, para ordenar as melhores respostas primeiro.
- Interface mais dinâmica com HTMX (busca enquanto digita, moderação sem
  recarregar a página) e visual responsivo.
- Lint e formatação automáticos com ``ruff`` e ``pre-commit`` no CI.
- API REST com Django REST Framework.


Créditos
--------

- Projeto original: Bryan Helmig e colaboradores da Zapier (veja
  ``AUTHORS.rst``).
- Modernização: Alanna Ferreira Machado, Eduarda Conceicao Leal e Maria Luisa
  Cunha Souza.

Licença BSD, a mesma do projeto original (veja ``LICENSE.rst``).
