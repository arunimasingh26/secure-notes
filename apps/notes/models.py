from django.db import models
from django.conf import settings


class Note(models.Model):
    title = models.CharField(max_length=255)
    encrypted_content = models.TextField()

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='owned_notes'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


class NotePermission(models.Model):

    ROLE_CHOICES = (
        ('owner', 'Owner'),
        ('editor', 'Editor'),
        ('viewer', 'Viewer'),
    )

    note = models.ForeignKey(
        Note,
        on_delete=models.CASCADE,
        related_name='permissions'
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='note_permissions'
    )

    role = models.CharField(max_length=10, choices=ROLE_CHOICES)

    class Meta:
        unique_together = ('note', 'user')

    def __str__(self):
        return f"{self.user.email} - {self.note.title} ({self.role})"
