import re
from django import template
from django.utils import timezone

from memberships.models import MembershipPlan
from trainers.models import Trainer

register = template.Library()


@register.simple_tag
def current_year():
    return timezone.now().year


@register.simple_tag(takes_context=True)
def active_menu(context, url_name):
    request = context['request']
    current = request.resolver_match.view_name if request.resolver_match else ''
    if current == url_name:
        return 'active'
    if ':' in url_name:
        namespace = url_name.split(':', 1)[0]
        if current.startswith(namespace + ':'):
            return 'active'
    return ''


@register.simple_tag
def top_trainers(limit=3):
    return Trainer.active_objects.order_by('-rating')[:limit]


@register.simple_tag
def active_membership_plans(limit=3):
    return MembershipPlan.active.all()[:limit]


@register.filter
def split_items(value):
    if not value:
        return []
    parts = re.split(r'[\n,|]+', str(value))
    return [part.strip() for part in parts if part.strip()]


@register.filter
def get_item(mapping, key):
    if isinstance(mapping, dict):
        return mapping.get(key)
    return ''


@register.filter
def subtract(value, arg):
    try:
        return int(value) - int(arg)
    except (TypeError, ValueError):
        return ''


@register.simple_tag(takes_context=True)
def query_transform(context, **kwargs):
    request = context['request']
    query = request.GET.copy()
    for key, value in kwargs.items():
        if value is None or value == '':
            query.pop(key, None)
        else:
            query[key] = value
    encoded = query.urlencode()
    return f'?{encoded}' if encoded else '?'
