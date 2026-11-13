from rest_framework import status
from rest_framework.test import APITestCase

from .models import Book, Comment, Thread

FIXTURES = ['categories.json', 'books.json', 'threads.json', 'comments.json']


class BookAPITest(APITestCase):
    fixtures = FIXTURES

    def test_category_list(self):
        res = self.client.get('/api/v1/categories/')
        self.assertEqual(res.status_code, 200)
        self.assertEqual(set(res.data[0]), {'id', 'name'})

    def test_book_list(self):
        res = self.client.get('/api/v1/books/')
        self.assertEqual(res.status_code, 200)
        self.assertEqual(set(res.data[0]), {'id', 'title', 'author', 'isbn', 'cover'})

    def test_book_detail(self):
        res = self.client.get('/api/v1/books/1/')
        self.assertEqual(res.status_code, 200)
        self.assertIn('name', res.data['category'])
        book = Book.objects.get(pk=1)
        self.assertEqual(res.data['num_of_threads'], book.threads.count())
        if res.data['thread_set']:
            self.assertEqual(
                set(res.data['thread_set'][0]),
                {'id', 'title', 'content', 'reading_date'},
            )

    def test_book_detail_404(self):
        self.assertEqual(self.client.get('/api/v1/books/9999/').status_code, 404)

    def test_get_only_endpoints_reject_post(self):
        for url in ['/api/v1/categories/', '/api/v1/books/', '/api/v1/books/1/',
                    '/api/v1/threads/', '/api/v1/books/search/?q=a']:
            self.assertEqual(self.client.post(url, {}).status_code, 405, url)

    def test_search(self):
        res = self.client.get('/api/v1/books/search/', {'q': '한강'})
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.data)
        for b in res.data:
            self.assertTrue('한강' in b['title'] or '한강' in b['author'])

    def test_search_empty(self):
        res = self.client.get('/api/v1/books/search/', {'q': ''})
        self.assertEqual(res.status_code, 400)
        self.assertIn('message', res.data)


class ThreadAPITest(APITestCase):
    fixtures = FIXTURES

    def test_thread_list(self):
        res = self.client.get('/api/v1/threads/')
        self.assertEqual(res.status_code, 200)
        self.assertEqual(set(res.data[0]), {'id', 'title', 'book'})
        self.assertIn('title', res.data[0]['book'])

    def test_thread_detail_get(self):
        res = self.client.get('/api/v1/threads/1/')
        self.assertEqual(res.status_code, 200)
        self.assertIn('title', res.data['book'])
        self.assertEqual(res.data['num_of_comments'], len(res.data['comment_set']))

    def test_thread_update(self):
        data = {'title': '수정', 'content': '수정 내용', 'reading_date': '2024-05-01'}
        res = self.client.put('/api/v1/threads/1/', data)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(Thread.objects.get(pk=1).title, '수정')

    def test_thread_update_invalid(self):
        res = self.client.put('/api/v1/threads/1/', {'title': ''})
        self.assertEqual(res.status_code, 400)

    def test_thread_delete(self):
        res = self.client.delete('/api/v1/threads/1/')
        self.assertEqual(res.status_code, 204)
        self.assertFalse(Thread.objects.filter(pk=1).exists())

    def test_create_thread(self):
        data = {'title': '새 글', 'content': '내용', 'reading_date': '2024-05-01'}
        res = self.client.post('/api/v1/books/1/threads/', data)
        self.assertEqual(res.status_code, 201)
        self.assertEqual(Thread.objects.get(pk=res.data['id']).book_id, 1)

    def test_create_thread_invalid_and_method(self):
        self.assertEqual(self.client.post('/api/v1/books/1/threads/', {}).status_code, 400)
        self.assertEqual(self.client.get('/api/v1/books/1/threads/').status_code, 405)


class CommentAPITest(APITestCase):
    fixtures = FIXTURES

    def test_create_comment(self):
        res = self.client.post('/api/v1/threads/1/comments/', {'content': '댓글'})
        self.assertEqual(res.status_code, 201)
        self.assertEqual(Comment.objects.get(pk=res.data['id']).thread_id, 1)
        self.assertEqual(self.client.get('/api/v1/threads/1/comments/').status_code, 405)
        self.assertEqual(self.client.post('/api/v1/threads/1/comments/', {}).status_code, 400)

    def test_comment_detail(self):
        res = self.client.get('/api/v1/comments/1/')
        self.assertEqual(res.status_code, 200)
        self.assertIn('title', res.data['thread'])

        res = self.client.put('/api/v1/comments/1/', {'content': '수정 댓글'})
        self.assertEqual(res.status_code, 200)
        self.assertEqual(Comment.objects.get(pk=1).content, '수정 댓글')

        self.assertEqual(self.client.delete('/api/v1/comments/1/').status_code, 204)
        self.assertFalse(Comment.objects.filter(pk=1).exists())
        self.assertEqual(self.client.post('/api/v1/comments/2/', {}).status_code, 405)
