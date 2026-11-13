from rest_framework import serializers

from .models import Book, Category, Comment, Thread


# F807 - 전체 카테고리 조회
class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ('id', 'name')


# F808, F815 - 전체 도서 조회 / 도서 검색
class BookListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = ('id', 'title', 'author', 'isbn', 'cover')


# F809 - 단일 도서 조회 (카테고리, 게시글 목록, 게시글 개수 포함)
class BookSerializer(serializers.ModelSerializer):
    class ThreadTitleSerializer(serializers.ModelSerializer):
        class Meta:
            model = Thread
            fields = ('id', 'title', 'content', 'reading_date')

    category = CategorySerializer(read_only=True)
    thread_set = ThreadTitleSerializer(source='threads', many=True, read_only=True)
    num_of_threads = serializers.IntegerField(source='threads.count', read_only=True)

    class Meta:
        model = Book
        fields = '__all__'


# F810 - 전체 게시글 조회 (대상 도서 제목 포함)
class ThreadListSerializer(serializers.ModelSerializer):
    class BookTitleSerializer(serializers.ModelSerializer):
        class Meta:
            model = Book
            fields = ('title',)

    book = BookTitleSerializer(read_only=True)

    class Meta:
        model = Thread
        fields = ('id', 'title', 'book')


# F813, F814 - 댓글 생성 / 단일 댓글 조회·수정 (대상 게시글 제목 포함)
class CommentSerializer(serializers.ModelSerializer):
    class ThreadTitleSerializer(serializers.ModelSerializer):
        class Meta:
            model = Thread
            fields = ('title',)

    thread = ThreadTitleSerializer(read_only=True)

    class Meta:
        model = Comment
        fields = '__all__'


# F811, F812 - 단일 게시글 조회·수정·삭제 / 게시글 생성
class ThreadSerializer(serializers.ModelSerializer):
    book = ThreadListSerializer.BookTitleSerializer(read_only=True)
    comment_set = CommentSerializer(source='comments', many=True, read_only=True)
    num_of_comments = serializers.IntegerField(
        source='comments.count', read_only=True
    )

    class Meta:
        model = Thread
        fields = '__all__'
