from django.urls import path
from . import views

urlpatterns = [
    path('', views.scrape_website, name='home'),
    path('download/<str:filename>/', views.download_csv, name='download_csv'),
    path('resume_scraping',views.resume_scraping_view,name='resume_scraping')

]
