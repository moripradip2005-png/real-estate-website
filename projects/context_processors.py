from .models import Director, SiteSettings


def site_settings(request):
    return {
        'site_settings': SiteSettings.get_settings(),
        'directors': Director.objects.filter(is_active=True)[:2],
    }
