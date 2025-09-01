import math
from typing import Any

from rest_framework import pagination
from rest_framework.response import Response


class CustomPagination(pagination.PageNumberPagination):
    """
    a custom pagination class, that provides 2 additional methods
    total_pages() -> returns an integer as the total number of pages in a paginated queryset
    current_pages -> returns the index of the current page in the paginator
    """

    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 100

    def get_paginated_response(self, data: Any):
        if self.page:
            total_pages = math.ceil(
                self.page.paginator.count / self.get_page_size(self.request)
            )
            return Response(
                {
                    "count": self.page.paginator.count,
                    "total_pages": total_pages,
                    "next": self.get_next_link(),
                    "previous": self.get_previous_link(),
                    "results": data,
                }
            )
        return super().get_paginated_response(data)
