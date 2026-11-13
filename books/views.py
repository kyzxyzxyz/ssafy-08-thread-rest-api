from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Book, Category, Comment, Thread
from .serializers import (
    BookListSerializer,
    BookSerializer,
    CategorySerializer,
    CommentSerializer,
    ThreadListSerializer,
    ThreadSerializer,
)


# F807
@api_view(['GET'])
def category_list(request):
    categories = Category.objects.all()
    serializer = CategorySerializer(categories, many=True)
    return Response(serializer.data)


# F808
@api_view(['GET'])
def book_list(request):
    books = Book.objects.all()
    serializer = BookListSerializer(books, many=True)
    return Response(serializer.data)


# F809
@api_view(['GET'])
def book_detail(request, book_pk):
    book = get_object_or_404(Book, pk=book_pk)
    serializer = BookSerializer(book)
    return Response(serializer.data)


# F815 (심화) - 제목/저자 검색: /api/v1/books/search/?q=검색어
@api_view(['GET'])
def book_search(request):
    query = request.GET.get('q', '').strip()
    if not query:
        return Response(
            {'message': '검색어를 입력해주세요.'}, status=status.HTTP_400_BAD_REQUEST
        )
    books = Book.objects.filter(Q(title__icontains=query) | Q(author__icontains=query))
    serializer = BookListSerializer(books, many=True)
    return Response(serializer.data)


# F810
@api_view(['GET'])
def thread_list(request):
    threads = Thread.objects.select_related('book')
    serializer = ThreadListSerializer(threads, many=True)
    return Response(serializer.data)


# F811
@api_view(['GET', 'PUT', 'DELETE'])
def thread_detail(request, thread_pk):
    thread = get_object_or_404(Thread, pk=thread_pk)

    if request.method == 'GET':
        serializer = ThreadSerializer(thread)
        return Response(serializer.data)

    elif request.method == 'PUT':
        serializer = ThreadSerializer(thread, data=request.data)
        if serializer.is_valid(raise_exception=True):
            serializer.save()
            return Response(serializer.data)

    elif request.method == 'DELETE':
        thread.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


# F812
@api_view(['POST'])
def create_thread(request, book_pk):
    book = get_object_or_404(Book, pk=book_pk)
    serializer = ThreadSerializer(data=request.data)
    if serializer.is_valid(raise_exception=True):
        serializer.save(book=book)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


# F813
@api_view(['POST'])
def create_comment(request, thread_pk):
    thread = get_object_or_404(Thread, pk=thread_pk)
    serializer = CommentSerializer(data=request.data)
    if serializer.is_valid(raise_exception=True):
        serializer.save(thread=thread)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


# F814
@api_view(['GET', 'PUT', 'DELETE'])
def comment_detail(request, comment_pk):
    comment = get_object_or_404(Comment, pk=comment_pk)

    if request.method == 'GET':
        serializer = CommentSerializer(comment)
        return Response(serializer.data)

    elif request.method == 'PUT':
        serializer = CommentSerializer(comment, data=request.data)
        if serializer.is_valid(raise_exception=True):
            serializer.save()
            return Response(serializer.data)

    elif request.method == 'DELETE':
        comment.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
