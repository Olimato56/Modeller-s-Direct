"""
URL configuration for modellers_direct project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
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
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from two_factor.urls import urlpatterns as tf_urls
from django.contrib.sitemaps.views import sitemap
from .sitemaps import StaticViewSitemap, KitSitemap, UserHelpSitemap, PostSitemap

sitemaps = {
    'static': StaticViewSitemap,
    'kits': KitSitemap,
    'help': UserHelpSitemap,
    'posts': PostSitemap,
}

urlpatterns = [
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps}, name='django.contrib.sitemaps.views.sitemap'),
    path('admin/', admin.site.urls),
    path('', include("user_int.urls")),
    path('login/', include("login.urls")),
    path('database/', include("modeldatabase.urls")),
    path('forum/', include("forum.urls")),
    path('notifications/', include('notifications.urls')),
    path('profile/', include('userprofile.urls')),
    path('helpcenter/', include('helpcenter.urls')),
    path('footers/', include('footers.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
