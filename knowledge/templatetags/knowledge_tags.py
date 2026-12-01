from hashlib import md5
from urllib.parse import urlencode

import markdown as markdown_lib #converte markdown para html
import nh3 #limpa o html gerado, removendo o que não está na lista permitida
from django import template
from django.utils.safestring import mark_safe #avisa que o resultado já é html

register = template.Library()

# o que o markdown pode gerar e continua permitido depois da limpeza
ALLOWED_TAGS = {
    'p', 'br', 'hr', 'strong', 'em', 'code', 'pre', 'blockquote',
    'ul', 'ol', 'li', 'a', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
}
ALLOWED_ATTRIBUTES = {'a': {'href', 'title'}}  # rel fica de fora: o nh3 já adiciona sozinho
ALLOWED_SCHEMES = {'http', 'https', 'mailto'}  # bloqueia javascript:, data: e outros

@register.filter(name='markdown')
def markdown_filter(value):
    """
    Converte texto em Markdown para HTML.

    Substitui o filtro do antigo django.contrib.markup (removido no
    Django 1.6). Os templates usam ``|striptags|markdown``, então as tags
    HTML digitadas pelo usuário são removidas antes da conversão.

    O striptags não pega links em Markdown, como [x](javascript:...),
    então o HTML gerado passa pelo nh3 antes do mark_safe (correção de XSS).
    """
    html = markdown_lib.markdown(value or '')
    clean = nh3.clean(
        html,
        tags=ALLOWED_TAGS,
        attributes=ALLOWED_ATTRIBUTES,
        url_schemes=ALLOWED_SCHEMES,
    )
    return mark_safe(clean)

@register.simple_tag
def get_gravatar(email, size=60, rating='g', default=None):
    """ Return url for a Gravatar. From Zinnia blog. """
    url = 'https://secure.gravatar.com/avatar/{0}.jpg'.format(
        md5(email.strip().lower().encode('utf-8')).hexdigest()
    )
    options = {'s': size, 'r': rating}
    if default:
        options['d'] = default

    url = '%s?%s' % (url, urlencode(options))
    return url.replace('&', '&amp;')


@register.simple_tag
def page_query(request, page_num):
    qs = request.GET.copy()
    qs['page'] = page_num
    return qs.urlencode().replace('&', '&amp;')