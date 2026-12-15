from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def is_professional(user):
    """True si el usuario tiene ProfessionalProfile."""
    if not user.is_authenticated:
        return False
    try:
        user.profile
        return True
    except Exception:
        return False


def is_client(user):
    """True si el usuario tiene ClientProfile."""
    if not user.is_authenticated:
        return False
    try:
        user.client_profile
        return True
    except Exception:
        return False


def get_user_role(user):
    if not user.is_authenticated:
        return None
    pro = is_professional(user)
    cli = is_client(user)
    if pro and cli:
        return 'both'
    if pro:
        return 'professional'
    if cli:
        return 'client'
    return None


def professional_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('/users/login/')
        if request.user.is_superuser:
            return view_func(request, *args, **kwargs)
        if not is_professional(request.user):
            messages.error(request, "Esta sección es solo para profesionales.")
            return redirect('client_dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper


def client_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('/users/login/')
        if request.user.is_superuser:
            return view_func(request, *args, **kwargs)
        if not is_client(request.user):
            messages.error(request, "Esta sección es solo para clientes.")
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper