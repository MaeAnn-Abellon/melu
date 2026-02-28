from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from django.contrib import messages
from django.db.models import Q
from .models import Book, Chapter
from .forms import BookForm, ChapterForm

# PDF generation imports
from django.http import HttpResponse
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from io import BytesIO


@login_required
@require_http_methods(["GET", "POST"])
def create_book(request):
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES)
        if form.is_valid():
            book = form.save(commit=False)
            book.author = request.user
            book.save()
            messages.success(request, 'Book created successfully!')
            return redirect('edit_book', slug=book.slug)
    else:
        form = BookForm()
    
    return render(request, 'books/create_book.html', {'form': form})


@login_required
@require_http_methods(["GET", "POST"])
def edit_book(request, slug):
    book = get_object_or_404(Book, slug=slug, author=request.user)
    
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES, instance=book)
        if form.is_valid():
            form.save()
            messages.success(request, 'Book updated successfully!')
            return redirect('book_detail', slug=book.slug)
    else:
        form = BookForm(instance=book)
    
    chapters = book.chapters.all()
    return render(request, 'books/edit_book.html', {
        'form': form,
        'book': book,
        'chapters': chapters
    })


@login_required
@require_http_methods(["POST"])
def delete_book(request, slug):
    book = get_object_or_404(Book, slug=slug, author=request.user)
    book.delete()
    messages.success(request, 'Book deleted successfully!')
    return redirect('my_books')


@require_http_methods(["GET"])
def book_detail(request, slug):
    book = get_object_or_404(Book, slug=slug)
    
    # Check if user can view (published or is author)
    if book.status == 'draft' and book.author != request.user:
        return redirect('discover_books')
    
    # Increment views
    if request.user != book.author:
        book.views += 1
        book.save(update_fields=['views'])
    
    chapters = book.chapters.all()
    return render(request, 'books/book_detail.html', {
        'book': book,
        'chapters': chapters
    })


@login_required
@require_http_methods(["GET"])
def download_book_pdf(request, slug):
    """Generate a PDF of the entire book including a cover page."""
    book = get_object_or_404(Book, slug=slug)
    if book.status == 'draft' and book.author != request.user:
        return redirect('discover_books')

    chapters = book.chapters.all()

    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    # cover page
    if book.cover_image:
        try:
            img_path = book.cover_image.path
            img_width = width * 0.6
            img_height = img_width * 1.4
            p.drawImage(img_path, (width - img_width) / 2, height - img_height - 80, width=img_width, height=img_height, preserveAspectRatio=True)
        except Exception:
            pass
    p.setFont("Helvetica-Bold", 26)
    p.drawCentredString(width / 2, height - 140, book.title)
    p.setFont("Helvetica", 16)
    p.drawCentredString(width / 2, height - 180, f"by {book.author.username}")
    p.setFont("Helvetica-Oblique", 12)
    text = book.description or ''
    text_obj = p.beginText(72, height - 220)
    for line in text.splitlines():
        text_obj.textLine(line)
    p.drawText(text_obj)
    p.showPage()

    # chapters
    for chap in chapters:
        p.setFont("Helvetica-Bold", 18)
        p.drawString(72, height - 72, f"Chapter {chap.chapter_number}: {chap.title}")
        p.setFont("Helvetica", 12)
        text_obj = p.beginText(72, height - 100)
        for line in chap.content.splitlines():
            text_obj.textLine(line)
        p.drawText(text_obj)
        p.showPage()

    p.save()
    pdf = buffer.getvalue()
    buffer.close()

    response = HttpResponse(pdf, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{book.slug}.pdf"'
    return response


@login_required
@require_http_methods(["GET", "POST"])
def create_chapter(request, slug):
    book = get_object_or_404(Book, slug=slug, author=request.user)
    
    if request.method == 'POST':
        form = ChapterForm(request.POST, request.FILES)
        if form.is_valid():
            chapter = form.save(commit=False)
            chapter.book = book
            chapter.save()
            messages.success(request, 'Chapter added successfully!')
            return redirect('edit_book', slug=book.slug)
    else:
        form = ChapterForm()
    
    return render(request, 'books/create_chapter.html', {
        'form': form,
        'book': book
    })


@login_required
@require_http_methods(["GET", "POST"])
def edit_chapter(request, slug, chapter_id):
    book = get_object_or_404(Book, slug=slug, author=request.user)
    chapter = get_object_or_404(Chapter, id=chapter_id, book=book)
    
    if request.method == 'POST':
        form = ChapterForm(request.POST, request.FILES, instance=chapter)
        if form.is_valid():
            form.save()
            messages.success(request, 'Chapter updated successfully!')
            return redirect('edit_book', slug=book.slug)
    else:
        form = ChapterForm(instance=chapter)
    
    return render(request, 'books/edit_chapter.html', {
        'form': form,
        'book': book,
        'chapter': chapter
    })


@login_required
@require_http_methods(["POST"])
def delete_chapter(request, slug, chapter_id):
    book = get_object_or_404(Book, slug=slug, author=request.user)
    chapter = get_object_or_404(Chapter, id=chapter_id, book=book)
    chapter.delete()
    messages.success(request, 'Chapter deleted successfully!')
    return redirect('edit_book', slug=book.slug)


@login_required
@require_http_methods(["GET"])
def my_books(request):
    books = request.user.books.all()
    return render(request, 'books/my_books.html', {'books': books})


@require_http_methods(["GET"])
def discover_books(request):
    query = request.GET.get('q', '')
    books = Book.objects.filter(status='published')
    
    if query:
        books = books.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(author__username__icontains=query)
        )
    
    books = books.order_by('-updated_at')
    return render(request, 'books/discover_books.html', {
        'books': books,
        'query': query
    })


@require_http_methods(["GET"])
def read_chapter(request, slug, chapter_id):
    book = get_object_or_404(Book, slug=slug)
    
    # Check if user can view
    if book.status == 'draft' and book.author != request.user:
        return redirect('discover_books')
    
    chapter = get_object_or_404(Chapter, id=chapter_id, book=book)
    chapters = book.chapters.all()
    
    return render(request, 'books/read_chapter.html', {
        'book': book,
        'chapter': chapter,
        'chapters': chapters
    })
