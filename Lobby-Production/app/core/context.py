from . import license
from .models import AppSetting
def brand(request):
    d = dict(AppSetting.objects.filter(key__in=["brand_name", "accent"]).values_list("key", "value"))
    return {"brand": d.get("brand_name") or "Lobby", "accent": d.get("accent") or "titanium", "license_days": license.days_left()}
