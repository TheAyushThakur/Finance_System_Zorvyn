from rest_framework.pagination import PageNumberPagination


class StandardPagination(PageNumberPagination):
    """ Applied globally to all list endpoints via settings.py. """
    page_size = 10                       
    page_size_query_param = 'page_size'  
    max_page_size = 100                  