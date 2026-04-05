from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    
    message = 'You must be an admin to perform this action.'

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role == 'admin'
        )


class IsAnalyst(BasePermission):
    
    message = 'You must be an analyst to perform this action.'

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role == 'analyst'
        )


class IsOwnerOrAdmin(BasePermission):
    message = 'You do not have permission to access this record.'

    def has_permission(self, request, view):
        return request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        if request.user.role == 'admin':
            if request.method in ('GET', 'HEAD', 'OPTIONS'):
                return True
            return obj.user == request.user 

        return obj.user == request.user