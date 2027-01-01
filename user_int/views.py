from modeldatabase.models import ModelKit, TipIssue, CompletedModel
from forum.models import Post
from django.apps import apps
from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.utils.text import slugify
from django.contrib import messages
from django.http import HttpResponse
from io import BytesIO
from django.core.files.uploadedfile import InMemoryUploadedFile
from PIL import Image, ImageOps
import os
from notifications.models import notification
from django.http import HttpResponseRedirect


def home(request):
    all_models = ModelKit.objects.filter(status='A').order_by('-totalviews')
    models = all_models[:10]
    all_posts = Post.objects.order_by('-views')
    posts = all_posts[:10]

    return render(request, "home.html", {'models': models, 'posts': posts})

#handle text submission
def handle_text_submission(request, model_class, post_key='submit_tip', **kwargs):
    if post_key in request.POST:
        message = request.POST.get('message')
        if message:
            model_class.objects.create(
                **kwargs
            )
            return True
    return False

def like_item(request, objid, objectDb, item_type):
    if request.user.is_authenticated:
        object = get_object_or_404(objectDb, id=objid)
        if request.user in object.likes.all():
            object.likes.remove(request.user)
        else:
            object.likes.add(request.user)
            owner = getattr(object, 'poster', getattr(object, 'user', None))
            likesNotification(object, owner, item_type)
            
    return HttpResponse(str(object.likes.count()))

def likesNotification(item, creator, item_type):
    like_count = item.likes.count()
    if like_count == 10:
        notification.objects.create(recipient=creator, message=f"Your {item_type} got 10 likes!", targetObject = item)
    elif like_count == 50:
        notification.objects.create(recipient=creator, message=f'<i class="fa-regular fa-fire"></i> Your {item_type} got 50 likes!', targetObject = item)
    elif like_count == 100:
        notification.objects.create(recipient=creator, message=f'<i class="fa-solid fa-fire"></i> Your {item_type} got 100 likes!', targetObject = item)

def report(request, model, modelField, reason=None):
    if request.user.is_authenticated:
        currentValue = getattr(model, modelField, False)

        if not currentValue: 
            setattr(model, modelField, True)
            if reason:
                model.reportReason = reason
            model.save()

def compress_image(file):

    img = Image.open(file)
    img = ImageOps.exif_transpose(img)
    
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")
    
    max_size = (1200, 1200)
    img.thumbnail(max_size, Image.Resampling.LANCZOS)
    
    output = BytesIO()
    img.save(output, format='JPEG', quality=60) 
    output.seek(0)
    
    base_name = os.path.splitext(file.name)[0] 

    true_file_size = output.getbuffer().nbytes

    compressed_file = InMemoryUploadedFile(
        output, 
        'ImageField', 
        f"{base_name}.jpg", 
        'image/jpeg', 
        true_file_size, 
        None
    )
    return compressed_file

def delete_item(request, model, item):
    itemToDelete = get_object_or_404(model, pk=item)
    if request.method == 'POST':
        itemToDelete.delete()
        return HttpResponseRedirect(request.META.get('HTTP_REFERER', '/'))
    return redirect('/')

BOT_KEYWORDS = (
    'bot', 'crawl', 'spider', 'slurp', 'uptime', 'cron',
    'curl', 'wget', 'python', 'headless', 'lighthouse',
    'bing', 'google', 'applebot', 'duckduck', 'semrush',
    'ahrefs', 'mj12bot', 'dotbot', 'yandex', 'baidu',
    'facebookexternalhit', 'twitterbot', 'discordbot',
)

def increment_views(request, obj, session_key, field_name='views'):
    user_agent = request.META.get('HTTP_USER_AGENT', '').lower()

    if not user_agent or any(keyword in user_agent for keyword in BOT_KEYWORDS):
        return

    if not request.session.get(session_key, false):
        current_views = getattr(obj, field_name, 0)
        setattr(obj, field_name, current_views + 1)
        obj.save(update_fields=[field_name])
        request.session[session_key] = True
        