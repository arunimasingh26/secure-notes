from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.contrib.auth import get_user_model

from .models import Note, NotePermission
from .serializers import NoteSerializer, NotePermissionSerializer
from .permissions import IsViewerOrAbove, IsEditorOrOwner, IsOwner

User = get_user_model()


class NoteListCreateView(generics.ListCreateAPIView):
    serializer_class = NoteSerializer

    def get_queryset(self):
        user = self.request.user

        # Return notes where user has any permission
        return Note.objects.filter(
            permissions__user=user
        ).distinct()

    def perform_create(self, serializer):
        serializer.save()


class NoteRetrieveView(generics.RetrieveAPIView):
    queryset = Note.objects.all()
    serializer_class = NoteSerializer
    permission_classes = [IsViewerOrAbove]


class NoteUpdateView(generics.UpdateAPIView):
    queryset = Note.objects.all()
    serializer_class = NoteSerializer
    permission_classes = [IsEditorOrOwner]


class NoteDeleteView(generics.DestroyAPIView):
    queryset = Note.objects.all()
    serializer_class = NoteSerializer
    permission_classes = [IsOwner]

class ShareNoteView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        note = get_object_or_404(Note, pk=pk)

        # Only owner can share
        if not NotePermission.objects.filter(
            note=note,
            user=request.user,
            role='owner'
        ).exists():
            return Response(
                {"detail": "Only owner can share this note."},
                status=status.HTTP_403_FORBIDDEN
            )

        email = request.data.get('email')
        role = request.data.get('role')

        if not email:
            return Response(
                {"detail": "Email is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if role not in ['editor', 'viewer']:
            return Response(
                {"detail": "Invalid role. Must be 'editor' or 'viewer'."},
                status=status.HTTP_400_BAD_REQUEST
            )

        target_user = get_object_or_404(User, email=email)

        # Prevent sharing with yourself
        if target_user == request.user:
            return Response(
                {"detail": "You already own this note."},
                status=status.HTTP_400_BAD_REQUEST
            )

        permission, created = NotePermission.objects.update_or_create(
            note=note,
            user=target_user,
            defaults={'role': role}
        )

        serializer = NotePermissionSerializer(permission)
        return Response(serializer.data, status=status.HTTP_200_OK)

class RevokeAccessView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request, pk):
        note = get_object_or_404(Note, pk=pk)

        # Only owner can revoke
        if not NotePermission.objects.filter(
            note=note,
            user=request.user,
            role='owner'
        ).exists():
            return Response(
                {"detail": "Only owner can revoke access."},
                status=status.HTTP_403_FORBIDDEN
            )

        email = request.data.get('email')

        if not email:
            return Response(
                {"detail": "Email is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        target_user = get_object_or_404(User, email=email)

        permission = get_object_or_404(
            NotePermission,
            note=note,
            user=target_user
        )

        if permission.role == 'owner':
            return Response(
                {"detail": "Cannot revoke owner access."},
                status=status.HTTP_400_BAD_REQUEST
            )

        permission.delete()

        return Response(
            {"detail": "Access revoked successfully."},
            status=status.HTTP_204_NO_CONTENT
        )

class NotePermissionListView(generics.ListAPIView):
    serializer_class = NotePermissionSerializer
    permission_classes = [IsOwner]

    def get_queryset(self):
        note = get_object_or_404(Note, pk=self.kwargs['pk'])
        return NotePermission.objects.filter(note=note)
