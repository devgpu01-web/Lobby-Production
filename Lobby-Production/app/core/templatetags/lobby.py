from django import template
register = template.Library()
@register.filter
def mask(phone, user):
    """Staff see 98••••••12; only the owner sees full customer numbers."""
    return phone if user.is_superuser or len(phone) < 6 else phone[:2] + "••••••" + phone[-2:]
