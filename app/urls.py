import requests
from django.urls import path, re_path
from app.views import *
from app.publisher_views import *



app_name = 'app'




urlpatterns = [
    path("login/",BooksAppAuthViewSet.as_view(), name="login"),
    path("create_book/", CreateBookViewSet.as_view(), name="create_book"),
    path("list_books/", BookListView.as_view(), name="list_books"),
    path("fetch_book/<uuid:pk>/", BookFetchView.as_view(), name="read_book"),
    path("delete_book/", BookDeleteView.as_view(), name="delete_book"),
    path('update_book/<int:pk>/', BookUpdateView.as_view(), name='update_book'),
    path('list_curriculum', CurriculumListApiView.as_view(), name='list_curruculum'),
    path('list_subjects', SubjectListAPIView.as_view(), name='list_subjects'),
    path('list_bookformats', BookFormatListAPIView.as_view(), name="list_book_formats"),
    path('add_book_review/', BookReviewCreationView.as_view(), name="add_book_review"),
    path('book/<uuid:book>/reviews/', BookReviewsListView.as_view(), name="list_book_reviews"),
    path('book/<uuid:book>/add_to_shelf/', AddToBookShelfView.as_view(), name="add_to_bookshelf"),
    path('myshelf/', FetchBooksFromShelfView.as_view(), name="fetch_my_shelf"),
    path('book/<uuid:book>/more_from_author/', FetchMoreBooksFromAuthorView.as_view(), name="more_from_author"),
    path('book/<uuid:book>/related_books/', FetchRelatedBooks.as_view(), name="get_related_books"),
    path('book/<uuid:book>/add_to_favorites/', AddToFavoriteShelfView.as_view(), name="add_to_favorites"),
    path('my_favorites/', FetchBooksFromFavoritesView.as_view(), name="fetch_user_favorites"),
    path('book/<uuid:book>/epub', DownLoadBookEPUB.as_view(), name="download_epub"),
    path('profiles/', PublisherProfilePageListCreate.as_view(), name='profile-list'),
    path('profiles/publisher/<uuid:publisher_id>/', PublisherProfilePageRetrieveView.as_view(), name='publisher-profile-retrieve'),
    re_path(r'^profiles/(?P<slug>[-\w]+)/$', PublisherProfilePageRetrieveUpdateDestroy.as_view(), name='profile-detail'),
    path('follow_publisher/<uuid:publisher>/', FollowPublisherView.as_view(), name="follow_publisher"),
    path('unfollow_publisher/<uuid:publisher>/', UnfollowPublisherView.as_view(), name="unfollow_publisher"),
    path("user_all_publishers/", UserGetPublishers.as_view(), name="get_all_publishers"),
    path("publishers/", GetPublishersView.as_view(), name="publishers-list"),
    path("book/<uuid:book_id>/manuscript/", UserGetBookManuscriptView.as_view(), name="get_book_manuscript"),
    path("book/<uuid:book_id>/snippet/", UserGetSnippetView.as_view(), name="get_book_snippet"),
    path("book/<uuid:book_id/admin_book_manuscript/", AdminGetManuscriptView.as_view(), name="admin_get_book_manuscript"),
    path("book/<uuid:book_id>/admin_get_snipprt/", AdminGetSnippetView.as_view(), name="admin_get_book_snippet"),
    
    
    ####### PUBLISHER SIDE URLS #############
    path('publisher/create/', PublisherCreateView.as_view(), name='create_publisher'),
    path('publisher/<uuid:id>/fech_details/', PublisherDetailsView.as_view(), name="fetch_publisher_details"),
    path('publisher/slate_token/<str:token>/fetch_details/', PublisherDetailsBySlateTokenView.as_view(), name='fetch_publisher_details_by_slate_token'),
    path('publisher/add_book/', PublisherAddBookView.as_view(), name='publisher_add_book'),
    path('publisher/login/', PublisherLoginViewSet.as_view(), name='publisher_login'),
    path('publisher/books',  PublisherBookListView.as_view(), name="get_publisher_books"),
    path('publisher/book/<uuid:book>/', PublisherGetBookView.as_view(), name="publisher_fetch_book"),
    path('publisher/book/<uuid:book>/update/', PublisherUpdateBookView.as_view(), name="publisher_update_book"),
    path('publisher/read_book/<uuid:book>/', PublisherReadBookView.as_view(), name='publisher_read_book'),
    path('publisher/<uuid:pk>/update/', PublisherUpdateAPIView.as_view(), name='publisher_update'),
    path('publisher/book/add_draft', PublisherAddBookDraftView.as_view(), name='add_book_draft'),
    path('publisher/bookshelf_stats/', PublisherBookShelfStatsView.as_view(), name='publisher_bookshelf_stats'),
    path('publisher/books/shelf_additions/', PublisherGetBookShelfAdditionRecords.as_view(), name='get_bookshelf_addition_records'),
    path('publisher/books/reads_earnings/', PublisherGetTotalBookReadsAndEarningsView.as_view(), name="names_and_earinigs"),
    path('publisher/category_reads/', PublisherTopCategoriesView.as_view(), name="publisher_cat_reads"),
    path('publisher/books_properties/', PublisherBookPropertiesView.as_view(), name='publisher_books_properties'),
    path('publisher/<uuid:book>/get_keywords', PublisherGetBookKeyWordsView.as_view(), name='get_book_keywords'),
    path('publisher/<uuid:publisher_id>/keywords/', PublisherKeywordsView.as_view(), name='publisher_keywords'),
    path('publisher/<uuid:publisher>/staff/', PublisherStaffListCreateView.as_view(), name='publisher_staff'),
    path('publisher/<uuid:publisher>/staff/<uuid:staff_id>/', PublisherStaffRetrieveUpdateDestroyView.as_view(), name='publisher_staff_detail'),
    path('publisher/link_staff/<str:link_code>/', LinkPublisherStaffView.as_view(), name='link_publisher_staff'),


    ####### ADMIN SIDE URLS #############
    path('admin/list_books/', AdminBookListView.as_view(), name='admin_list_books'),
    path('admin/book/<uuid:book_id>/publish/', AdminPublishBookView.as_view(), name='admin_publish_book'),
    path('admin/book/<uuid:book_id>/unpublish/', AdminUnpublishBookView.as_view(), name='admin_unpublish_book'),
    path('admin/book/<uuid:book_id>/reject/', AdminRejectBookView.as_view(), name='admin_reject_book'),
]
