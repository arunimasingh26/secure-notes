from rest_framework.permissions import BasePermission
from .models import NotePermission


class IsViewerOrAbove(BasePermission):
    """
    Allows access if user has viewer, editor, or owner role.
    """

    def has_object_permission(self, request, view, obj):
        return NotePermission.objects.filter(
            note=obj,
            user=request.user,
            role__in=['viewer', 'editor', 'owner']
        ).exists()


class IsEditorOrOwner(BasePermission):
    """
    Allows access only if user is editor or owner.
    """

    def has_object_permission(self, request, view, obj):
        return NotePermission.objects.filter(
            note=obj,
            user=request.user,
            role__in=['editor', 'owner']
        ).exists()


class IsOwner(BasePermission):
    """
    Allows access only if user is owner.
    """

    def has_object_permission(self, request, view, obj):
        return NotePermission.objects.filter(
            note=obj,
            user=request.user,
            role='owner'
        ).exists()
