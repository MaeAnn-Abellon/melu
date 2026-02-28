from django.urls import path
from . import views

urlpatterns = [
    # Book URLs
    path('create/', views.create_book, name='create_book'),
    path('my-books/', views.my_books, name='my_books'),
    path('discover/', views.discover_books, name='discover_books'),
    path('<slug:slug>/', views.book_detail, name='book_detail'),
    path('<slug:slug>/download/', views.download_book_pdf, name='download_book_pdf'),
    path('<slug:slug>/edit/', views.edit_book, name='edit_book'),
    path('<slug:slug>/delete/', views.delete_book, name='delete_book'),
    
    # Chapter URLs
    path('<slug:slug>/chapter/create/', views.create_chapter, name='create_chapter'),
    path('<slug:slug>/chapter/<int:chapter_id>/', views.read_chapter, name='read_chapter'),
    path('<slug:slug>/chapter/<int:chapter_id>/edit/', views.edit_chapter, name='edit_chapter'),
    path('<slug:slug>/chapter/<int:chapter_id>/delete/', views.delete_chapter, name='delete_chapter'),
]
