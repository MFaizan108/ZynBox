"""Reusable DRF permission classes."""
from rest_framework import permissions


class IsAdminOrReadOnly(permissions.BasePermission):
    """Allow safe read methods to anyone; restrict writes to staff/admin users."""

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return bool(request.user and request.user.is_staff)


class IsOwner(permissions.BasePermission):
    """Object-level permission allowing only owners to access or mutate."""

    def has_object_permission(self, request, view, obj):
        return getattr(obj, "user_id", None) == request.user.id
