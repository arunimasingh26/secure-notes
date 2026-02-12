from django.urls import path
from .views import (
    NoteListCreateView,
    NoteRetrieveView,
    NoteUpdateView,
    NoteDeleteView,
    ShareNoteView,
    RevokeAccessView,
    NotePermissionListView,
)

urlpatterns = [
    path('', NoteListCreateView.as_view(), name='note-list-create'),
    path('<int:pk>/', NoteRetrieveView.as_view(), name='note-detail'),
    path('<int:pk>/update/', NoteUpdateView.as_view(), name='note-update'),
    path('<int:pk>/delete/', NoteDeleteView.as_view(), name='note-delete'),
    path('<int:pk>/share/', ShareNoteView.as_view(), name='note-share'),
    path('<int:pk>/revoke/', RevokeAccessView.as_view(), name='note-revoke'),
    path('<int:pk>/permissions/', NotePermissionListView.as_view(), name='note-permissions'),
]
