from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from django.contrib import messages
from .forms import RegisterForm, LoginForm, UserProfileForm
from .models import UserProfile
from books.models import Book


@require_http_methods(["GET", "POST"])
def register(request):
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.first_name = form.cleaned_data.get('first_name', '')
            user.last_name = form.cleaned_data.get('last_name', '')
            user.save()
            login(request, user)
            return redirect('home')
    else:
        form = RegisterForm()
    
    return render(request, 'users/register.html', {'form': form})


@require_http_methods(["GET", "POST"])
def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                login(request, user)
                return redirect('home')
            else:
                form.add_error(None, 'Invalid username or password.')
    else:
        form = LoginForm()
    
    return render(request, 'users/login.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    return redirect('login')


def landing(request):
    if request.user.is_authenticated:
        return redirect('home')
    return render(request, 'landing.html')


@login_required
def home(request):
    # Get published books from other users
    other_users_books = Book.objects.filter(status='published').exclude(author=request.user).order_by('-created_at')[:6]
    
    context = {
        'user': request.user,
        'other_users_books': other_users_books
    }
    return render(request, 'home.html', context)


@require_http_methods(["GET"])
def profile(request, username):
    user = get_object_or_404(User, username=username)
    books = user.books.filter(status='published')
    
    # Get or create profile for users who didn't have one when UserProfile was created
    profile, created = UserProfile.objects.get_or_create(user=user)

    context = {
        'profile_user': user,
        'profile': profile,
        'books': books,
        'is_owner': request.user == user
    }
    return render(request, 'users/profile.html', context)


@login_required
@require_http_methods(["GET", "POST"])
def edit_profile(request):
    profile = request.user.profile

    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            # Update first and last name
            request.user.first_name = form.cleaned_data.get('first_name', '')
            request.user.last_name = form.cleaned_data.get('last_name', '')
            request.user.save()

            # Save profile
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile', username=request.user.username)
    else:
        form = UserProfileForm(instance=profile, initial={
            'first_name': request.user.first_name,
            'last_name': request.user.last_name
        })

    return render(request, 'users/edit_profile.html', {'form': form})
