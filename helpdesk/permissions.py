# permissions.py
from rest_framework import permissions

# =========================
# Admin Only Permission
# =========================
class IsAdmin(permissions.BasePermission):
    """
    Allows access only to admin users (is_staff=True).
    """
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_staff)


# =========================
# Owner Only Permission
# =========================
class IsOwner(permissions.BasePermission):
    """
    Object-level permission to allow users to access only their own objects.
    Works for models with a `user` ForeignKey.
    """
    def has_object_permission(self, request, view, obj):
        return obj.user == request.user


# =========================
# Admin or Owner Permission
# =========================
class IsAdminOrOwner(permissions.BasePermission):
    """
    Allows access if the user is admin or owner of the object.
    """
    def has_object_permission(self, request, view, obj):
        return request.user.is_staff or obj.user == request.user


# =========================
# Read-Only Permission
# =========================
class ReadOnly(permissions.BasePermission):
    """
    Allows read-only access (GET, HEAD, OPTIONS).
    """
    def has_permission(self, request, view):
        return request.method in permissions.SAFE_METHODS