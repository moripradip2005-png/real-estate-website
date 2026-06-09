from functools import wraps

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import redirect


def dashboard_login_required(view_func):
    @wraps(view_func)
    @login_required(login_url='dashboard:login')
    def wrapper(request, *args, **kwargs):
        if not request.user.is_staff:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'message': 'Unauthorized'}, status=403)
            return redirect('dashboard:login')
        try:
            profile = request.user.admin_profile
            if not profile.is_active:
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'success': False, 'message': 'Account disabled'}, status=403)
                return redirect('dashboard:login')
        except Exception:
            pass
        return view_func(request, *args, **kwargs)
    return wrapper
