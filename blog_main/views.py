from django.http import HttpResponse
from django.shortcuts import redirect, render
from blogs.forms import RegistrationForm
from blogs.models import Blog, Category
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import auth
from django.contrib.auth.models import Group, Permission, User
def home(request):
    categories=Category.objects.all()
    featured_posts=Blog.objects.filter(is_featured=True,status="Published")
    posts=Blog.objects.filter(is_featured=False,status="Published")
    context={'categories':categories,"featured_posts":featured_posts,"posts":posts,}
    return render(request,'home.html',context)
def register(request):
    if request.method=='POST':
        form=RegistrationForm(request.POST)
        username=request.POST.get('username')
        users=User.objects.filter(username=username)
        if users:
            print("User Exists")
        if form.is_valid():
            user=form.save(commit=False)
            user.is_staff=True
            user.save()
            form.save_m2m()
            editor_group, _ = Group.objects.get_or_create(name='Editor')
            editor_group.permissions.set(Permission.objects.filter(
                content_type__app_label='blogs',
                codename__in={
                    'add_blog',
                    'change_blog',
                    'delete_blog',
                    'view_blog',
                },
            ))
            user.groups.add(editor_group)
            return redirect('login')
        else:
            print(form.errors)
    else:
        form=RegistrationForm()
    context={'form':form}
    return render(request,'register.html',context)
def login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            editor_group = Group.objects.filter(name='Editor').first()
            if editor_group:
                editor_group.permissions.set(Permission.objects.filter(
                    content_type__app_label='blogs',
                    codename__in={
                        'add_blog',
                        'change_blog',
                        'delete_blog',
                        'view_blog',
                    },
                ))
            auth.login(request, user)
            return redirect('home')
    else:
        form = AuthenticationForm()

    return render(request, 'login.html', {"form": form})
def logout(request):
    auth.logout(request)
    return redirect('home')