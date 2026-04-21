from django.shortcuts import render, redirect
from django.contrib.auth.views import LoginView
from django.urls import reverse_lazy
from django.contrib.auth import get_user_model
from django.contrib import messages

User = get_user_model()

# Create your views here.

class CustomLoginView(LoginView):
    template_name = 'users/login.html'
    redirect_authenticated_user = True
    next_page = reverse_lazy('admin:index')
    
    # Specify username field as name
    username_field = 'name'

def register(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email', '')  # Set default value as empty string
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')

        # Form validation
        if not name or not password1 or not password2:  # Only check required fields
            return render(request, 'users/register.html', {
                'error': 'Username and password are required',
                'values': {'name': name, 'email': email}
            })
        
        if password1 != password2:
            return render(request, 'users/register.html', {
                'error': 'Passwords do not match',
                'values': {'name': name, 'email': email}
            })
        
        if User.objects.filter(name=name).exists():
            return render(request, 'users/register.html', {
                'error': 'Username already exists',
                'values': {'name': name, 'email': email}
            })
        
        if email and User.objects.filter(email=email).exists():  # Only check if email is provided
            return render(request, 'users/register.html', {
                'error': 'Email already registered',
                'values': {'name': name, 'email': email}
            })

        # Create new user
        try:
            user = User.objects.create_user(
                name=name,
                email=email,
                is_staff=True,
                password=password1
            )
            messages.success(request, 'Registration successful! Please login.')
            return redirect('login')
        except Exception as e:
            return render(request, 'users/register.html', {
                'error': f'Registration failed: {str(e)}',
                'values': {'name': name, 'email': email}
            })

    return render(request, 'users/register.html')
