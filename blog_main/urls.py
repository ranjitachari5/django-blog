"""
URL configuration for blog_main project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import include, path, re_path
from django.conf.urls.static import static
from . import settings
from . import views
from blogs import views as BlogView
urlpatterns = [
    path('admin/', admin.site.urls),
    path('',views.home,name='home'),
    path('category/',include('blogs.urls'),),
    # search blogs
    path('blog/<slug:slug>',BlogView.blogs,name='blog'),
    path('blog/delete_comment/<int:pk>',BlogView.delete_comment,name='delete_comment'),
    path('blogs/search',BlogView.search,name='search'),

    # login and register
    path('register/',views.register,name='register'),
    path('login/',views.login,name='login'),
    path('logout/',views.logout,name='logout'),
    #dashboard
    path('dashboard/',include('dashboard.urls')),
    re_path(r'^media/(?P<path>.*)$', BlogView.serve_media),
]+static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)
