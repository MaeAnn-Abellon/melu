from django.contrib import admin
from .models import Book, Chapter


class ChapterInline(admin.TabularInline):
    model = Chapter
    extra = 0
    fields = ('chapter_number', 'title', 'created_at', 'updated_at')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'category', 'status', 'views', 'created_at')
    list_filter = ('status', 'category', 'created_at', 'author')
    search_fields = ('title', 'description', 'author__username')
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ('created_at', 'updated_at', 'views')
    inlines = [ChapterInline]
    fieldsets = (
        ('Book Information', {
            'fields': ('title', 'slug', 'description', 'author', 'cover_image', 'category')
        }),
        ('Status', {
            'fields': ('status',)
        }),
        ('Statistics', {
            'fields': ('views', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Chapter)
class ChapterAdmin(admin.ModelAdmin):
    list_display = ('get_book_title', 'chapter_number', 'title', 'created_at')
    list_filter = ('book', 'created_at')
    search_fields = ('title', 'book__title', 'content')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Chapter Information', {
            'fields': ('book', 'chapter_number', 'title')
        }),
        ('Content', {
            'fields': ('content',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def get_book_title(self, obj):
        return obj.book.title
    get_book_title.short_description = 'Book'
