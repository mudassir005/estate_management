from django.shortcuts import redirect
from django.contrib import messages
from functools import wraps
 
 
def admin_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if not request.user.is_admin():
            messages.error(request, 'Access denied. Admin privileges required.')
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper
 
 
def editor_required(view_func):
    """Admin or Data Entry can access"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if not request.user.can_edit():
            messages.error(request, 'Access denied. You have view-only access.')
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper
 
 
def login_required_custom(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return wrapper
 
