from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from modeldatabase.models import ModelKit
from helpcenter.models import UserHelp
from forum.models import Post

class StaticViewSitemap(Sitemap):
    priority = 0.8
    changefreq = 'weekly'

    def items(self):
        return['home', 'databasehome', 'beginnerhelp', 'helpcenter', 'userhelp']

    def location(self, item):
        return reverse(item)

class KitSitemap(Sitemap):
    priority = 0.9
    changefreq = 'daily'

    def items(self):
        return ModelKit.objects.all()

    def location(self, kit):
        return reverse('car-template', args=[kit.slug])

class UserHelpSitemap(Sitemap):
    priority = 0.5
    changefreq = 'daily'

    def items(self):
        return UserHelp.objects.all()

    def location(self, userHelp):
        return reverse('userhelp-template', args=[userHelp.slug])

class PostSitemap(Sitemap):
    priority = 0.7
    changefreq = 'daily'

    def items(self):
        return Post.objects.all()

    def location(self, post):
        return reverse('post-template', args=[post.slug])