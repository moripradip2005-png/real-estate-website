import json

from django.http import JsonResponse
from django.views.generic import TemplateView

from dashboard.mixins import DashboardMixin
from dashboard.utils import get_chart_data, get_dashboard_stats, get_recent_activities


class DashboardHomeView(DashboardMixin, TemplateView):
    template_name = 'dashboard/index.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['stats'] = get_dashboard_stats()
        context['activities'] = get_recent_activities()
        context['chart_data'] = json.dumps(get_chart_data())
        return context


def chart_data_api(request):
    if not request.user.is_authenticated or not request.user.is_staff:
        return JsonResponse({'success': False}, status=403)
    return JsonResponse({'success': True, 'data': get_chart_data()})
