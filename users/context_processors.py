def role_context(request):
    context = {
        'is_professional_user': False,
        'is_client_user': False,
    }
    if request.user.is_authenticated:
        if request.user.is_superuser:
            context['is_professional_user'] = True
            context['is_client_user'] = True
        else:
            try:
                request.user.profile
                context['is_professional_user'] = True
            except Exception:
                pass
            try:
                request.user.client_profile
                context['is_client_user'] = True
            except Exception:
                pass
    return context