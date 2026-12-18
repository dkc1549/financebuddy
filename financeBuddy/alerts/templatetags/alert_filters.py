from django import template

register = template.Library()

@register.filter(name='alert_badge')
def alert_badge(status):
    return {
        'BELOW_LIMIT': 'info',
        'NEAR_LIMIT': 'warning',
        'OVER_LIMIT': 'danger'
    }.get(status, 'secondary')