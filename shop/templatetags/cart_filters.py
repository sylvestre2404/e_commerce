from django import template
register = template.Library()

@register.filter
def mul(value, arg):
    return value * arg

@register.filter
def sum_attr(items, attr):
    total = 0
    for item in items:
        total += getattr(item, attr, 0)
    return total
