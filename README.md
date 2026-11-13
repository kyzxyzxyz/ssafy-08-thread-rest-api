# 08-pjt : DB 설계를 활용한 REST API 설계

AI 기반 도서 분석과 창작 지원 통합 솔루션 서비스의 도서 커뮤니티 API 서버 (Django 5.2 + DRF)

## 실행 방법

```bash
python -m venv venv
source venv/Scripts/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata categories.json books.json threads.json comments.json
python manage.py runserver
```

테스트: `python manage.py test books`

## 모델 (ERD)

```
Category 1 ── N Book 1 ── N Thread 1 ── N Comment
```

| 모델 | 필드 |
| --- | --- |
| Category | name |
| Book | category(FK), title, description, isbn, cover, publisher, pub_date, author, customer_review_rank |
| Thread | book(FK), title, content, reading_date, created_at, updated_at |
| Comment | thread(FK), content, created_at, updated_at |

## API 명세 (`/api/v1/`)

| 번호 | view | URL | Method | 설명 |
| --- | --- | --- | --- | --- |
| F807 | category_list | `categories/` | GET | 전체 카테고리 (id, name) |
| F808 | book_list | `books/` | GET | 전체 도서 (id, title, author, isbn, cover) |
| F809 | book_detail | `books/<book_pk>/` | GET | 단일 도서 + 카테고리, 게시글 목록, 게시글 수 |
| F810 | thread_list | `threads/` | GET | 전체 게시글 (id, title, 도서 제목) |
| F811 | thread_detail | `threads/<thread_pk>/` | GET / PUT / DELETE | 게시글 + 도서 제목, 댓글 목록, 댓글 수 / 수정 / 삭제 |
| F812 | create_thread | `books/<book_pk>/threads/` | POST | 게시글 생성 (title, content, reading_date) |
| F813 | create_comment | `threads/<thread_pk>/comments/` | POST | 댓글 생성 (content) |
| F814 | comment_detail | `comments/<comment_pk>/` | GET / PUT / DELETE | 댓글 + 게시글 제목 / 수정 / 삭제 |
| F815 | book_search | `books/search/?q=<검색어>` | GET | 제목·저자 검색, 검색어 없으면 400 + 안내 메시지 |

- 허용되지 않은 Method 요청은 `@api_view`에 의해 **405** 응답 (NF803)
- 존재하지 않는 리소스는 **404**, 유효하지 않은 데이터는 **400**
- 생성 **201**, 삭제 **204**
- 브라우저 요청 시 DRF Browsable API(HTML), API 클라이언트 요청 시 JSON 반환

### URL 설계 의도
- 자원은 복수형 명사(`books`, `threads`, `comments`)로, 동작은 HTTP Method로 표현
- 게시글은 도서에, 댓글은 게시글에 종속되므로 생성 시 부모 자원을 경로에 포함 (`books/1/threads/`)
- 검색은 자원 식별이 아닌 필터링이므로 query string(`?q=`) 사용

## 협업 원칙 (NF801)

- **Branch 전략** : GitHub Flow 기반
  - `master` : 배포 가능한 안정 버전
  - `feature/<기능명>` : 기능 단위 개발 후 Merge Request로 병합
- **Commit 메시지** : `type: 내용` (feat, fix, docs, refactor, test, chore)
  - 하나의 기능/수정이 완료되어 동작을 확인한 시점에 commit

### Commit 내역

![GitLab commit 내역](images/git_commits.png)

## 실행 결과

### F807 category_list
![F807](images/F807_category_list.png)

### F808 book_list
![F808](images/F808_book_list.png)

### F809 book_detail
![F809](images/F809_book_detail.png)

### F810 thread_list
![F810](images/F810_thread_list.png)

### F811 thread_detail
- GET
![F811 GET](images/F811_thread_detail_GET.png)
- PUT
![F811 PUT](images/F811_thread_detail_PUT.png)
- DELETE
![F811 DELETE](images/F811_thread_detail_DELETE.png)

### F812 create_thread
- POST
![F812 POST](images/F812_create_thread_POST.png)
- GET → 405
![F812 405](images/F812_create_thread_GET_405.png)

### F813 create_comment
- POST
![F813 POST](images/F813_create_comment_POST.png)
- GET → 405
![F813 405](images/F813_create_comment_GET_405.png)

### F814 comment_detail
- GET
![F814 GET](images/F814_comment_detail_GET.png)
- PUT
![F814 PUT](images/F814_comment_detail_PUT.png)
- DELETE
![F814 DELETE](images/F814_comment_detail_DELETE.png)

### F815 도서 검색 (심화)
- `?q=데미안`
![F815 데미안](images/F815_search_demian.png)
- `?q=한강`
![F815 한강](images/F815_search_hangang.png)
- `?q=` (검색어 없음)
![F815 empty](images/F815_search_empty.png)

## 학습 내용

- `@api_view`로 허용 Method를 제한하고 DRF가 405를 자동 응답하는 방식
- `ModelSerializer`의 중첩 serializer, `source='threads.count'` 등을 이용한 역참조 데이터 표현
- `read_only` 필드와 `serializer.save(book=book)`으로 FK를 URL에서 주입하는 패턴
- 상황별 HTTP 상태 코드(200/201/204/400/404/405) 선택

## 느낀 점

### 최기영

처음에는 view 함수마다 serializer 하나씩만 쓰면 될 거라고 생각했는데, 같은 Thread 모델이라도 목록에서는 id·제목·도서 제목만, 상세에서는 댓글 목록과 댓글 수까지 보여줘야 해서 요구사항마다 응답 형태가 다르다는 점을 실감했습니다. 중첩 serializer와 `source='comments.count'` 같은 역참조 표현을 쓰면서 모델 간 N:1 관계가 API 응답에 어떻게 드러나는지 정리할 수 있었습니다.

URL을 설계할 때는 "게시글은 도서에 속하고, 댓글은 게시글에 속한다"는 관계를 경로(`books/<pk>/threads/`, `threads/<pk>/comments/`)로 표현하고, 생성 시 부모 객체를 URL에서 받아 `serializer.save(book=book)`으로 넣는 방식이 깔끔하다고 느꼈습니다. 반면 검색은 자원을 식별하는 게 아니라 필터링이기 때문에 query string을 쓰는 것이 맞다는 것도 구분하게 되었습니다.

또 `@api_view`로 허용 메서드만 지정해도 405가 자동으로 처리되고, 상황에 따라 201·204·400·404를 정확히 돌려주는 것만으로도 API를 쓰는 입장에서 훨씬 이해하기 쉬워진다는 점을 배웠습니다. 테스트 코드를 작성해 각 엔드포인트의 상태 코드와 응답 필드를 확인하니, 수정 후에도 기능이 깨지지 않았는지 바로 확인할 수 있어 든든했습니다.

### 최묘석
이번 프로젝트에서는 Django REST Framework를 활용하여 도서, 게시글, 댓글 데이터를 관리하는 REST API를 구현하면서, 이전에 배웠던 Django의 모델과 View가 API 서버에서 어떻게 활용되는지 이해할 수 있었습니다.

특히 DB 모델 간의 관계를 설계하는 과정이 중요하다는 것을 느꼈습니다. 도서와 게시글, 게시글과 댓글이 각각 N:1 관계를 가지고 있기 때문에, 단순히 데이터를 저장하는 것뿐만 아니라 특정 도서를 조회했을 때 관련 게시글과 개수까지 함께 반환하도록 구현해야 했습니다. 이 과정에서 ForeignKey와 역참조의 개념을 실제 API 응답에 적용해 볼 수 있었습니다.

또한 Serializer가 단순히 데이터를 JSON으로 변환하는 역할만 하는 것이 아니라, 요청받은 데이터의 유효성을 검증하고 필요한 필드만 선택하여 응답하는 역할도 한다는 점을 배웠습니다. 같은 모델을 사용하더라도 목록 조회와 상세 조회에서 필요한 정보가 다르기 때문에, 목적에 따라 Serializer를 구분하여 설계하는 것이 중요하다는 것을 알게 되었습니다.

마지막으로 Postman을 활용하여 GET, POST, PUT, DELETE 요청을 직접 테스트하면서 HTTP Method와 상태 코드의 의미를 보다 명확하게 이해할 수 있었습니다. 특히 정상적인 요청뿐만 아니라 잘못된 요청에 대해서도 적절한 상태 코드를 반환해야 한다는 점에서, API를 구현할 때는 기능의 동작뿐만 아니라 예외 상황까지 고려해야 한다는 것을 느꼈습니다.

이번 프로젝트를 통해 REST API의 기본적인 구현 흐름을 익힐 수 있었으며, 앞으로 프로젝트를 진행할 때도 데이터베이스의 관계와 API의 응답 구조를 먼저 설계하는 습관이 필요하다고 생각했습니다.
