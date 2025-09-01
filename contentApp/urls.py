from django.urls import include, path
from rest_framework.routers import DefaultRouter

from contentApp import views
router = DefaultRouter()
router.register(r"standards", views.StandardViewset, basename="standards")
router.register(r"grades", views.GradeViewset, basename="grades")
router.register(r"subjects", views.SubjectViewset, basename="subjects")
router.register(r"units", views.UnitViewset, basename="units")
router.register(r"themes", views.ThemeViewset, basename="themes")

app_name = "contentApp"


urlpatterns = [
    path(r"", include(router.urls)),
    path(
        "upload_thumbnail/",
        views.ThumbnailUploadView.as_view(),
        name="upload_thumbnail",
    ),
    path("upload_content/", views.ContentUploadView.as_view(), name="upload_content"),
    # path("add_skills/<uuid:pk>/", AddSkillToContent.as_view(), name="add_skills"),
    path("list_content/", views.ContentListView.as_view(), name="list_content"),
    path(
        "update_content/<uuid:pk>/",
        views.ContentUpdateView.as_view(),
        name="update_content",
    ),
    path(
        "delete_content/<uuid:pk>/",
        views.ContentDeleteView.as_view(),
        name="delete_content",
    ),
    path("categories/", views.GetCategoriesView.as_view(), name="get_categories"),
    path("grade_levels/", views.GetGradeLevelsView.as_view(), name="get_grade_levels"),
    path(
        "fetch_content/<uuid:pk>/",
        views.ContentFetchView.as_view(),
        name="fetch content",
    ),
    path(
        "upload_quezes_from_sheet/",
        views.UploadQuizesFromSpreadSheet.as_view(),
        name="uplad_quizes_from_sheet",
    ),
    path(
        "school/<uuid:school>/content/<uuid:content>/download/",
        views.DownLoadContentFromSlate.as_view(),
        name="download_content_from_slate",
    ),
    path(
        "get_content_keywords/<uuid:content>/",
        views.GetContentKeyWordsView.as_view(),
        name="get_contents",
    ),
    path("buy_content/", views.SchoolBuyContentView.as_view(), name="buy_content"),
    path("upload_csvq/", views.CSVQUploadView.as_view(), name="upload-csvq"),
    path(
        "similar/<uuid:content_id>/",
        views.SimilarContentsView.as_view(),
        name="similar_contents",
    ),
    path(
        "publisher/<uuid:publisher_id>/follow_status/",
        views.GetPublisherFollowStatusView.as_view(),
        name="publisher_follow_status",
    ),
    # Publisher side urls
    path(
        "publisher_contents_list",
        views.PublisherGetContentsView.as_view(),
        name="list_publisher_contents",
    ),
    path(
        "approve_content/<uuid:pk>/",
        views.ContentApprovalView.as_view(),
        name="approve_content",
    ),
    path(
        "unpublish_content/<uuid:pk>/",
        views.ContentUnpublishView.as_view(),
        name="unpublish_content",
    ),
    path(
        "publisher_content/<uuid:content_id>/file/",
        views.PublisherGetContentFile.as_view(),
        name="publisher_get_content_file",
    ),
    path(
        "publisher_content/<uuid:content_id>/snippet/",
        views.PublisherGetContentSnippet.as_view(),
        name="publisher_get_content_snippet",
    ),
    # admin side urls
    path(
        "admin/content_list/",
        views.AdminContentsView.as_view(),
        name="admin_list_contents",
    ),
    path(
        "admin/content/<uuid:content_id>/reject/",
        views.AdminContentRejectView.as_view(),
        name="admin_reject_content",
    ),
    path(
        "admin/content/<uuid:pk>/update/",
        views.AdminContentUpdateView.as_view(),
        name="admin_update_content",
    ),
    path(
        "admin/content/<uuid:pk>/view/",
        views.AdminViewContentView.as_view(),
        name="admin_view_content",
    ),
    path(
        "skills/",
        views.SkillViewset.as_view({"get": "list", "post": "create"}),
        name="skill_request",
    ),
    path("bulk-upload/", views.BulkUploadViewset.as_view(), name="bulk_upload"),
    path("grade-summary/", views.GradeSummary.as_view(), name="grade_summary"),
]

