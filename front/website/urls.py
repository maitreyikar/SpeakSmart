# urls.py
from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

# Define urlpatterns first
urlpatterns = [
    path('', views.home, name='home'),
    # path('login/', views.login_user, name='login'),  # Uncomment if a separate login page is added
    path('upload_video/', views.upload_video, name='upload_video'),
    path('logout/', views.logout_user, name='logout'),
    path('register/', views.register_user, name='register'),
    path('result/', views.view_result, name = "view_result"),
    path('progress/', views.progress, name='progress'),
    path('history/', views.plot_progress, name='history_graphs'),
    path('progress/details/', views.video_details, name='video_details')


]

# Add media URL patterns for serving media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
