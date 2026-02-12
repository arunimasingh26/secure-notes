from rest_framework import serializers
from django.db import transaction
from django.contrib.auth import get_user_model
from .models import Note, NotePermission
from .services import EncryptionService

User = get_user_model()


class NoteSerializer(serializers.ModelSerializer):
    content = serializers.CharField(write_only=True)
    decrypted_content = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Note
        fields = (
            'id',
            'title',
            'content',
            'decrypted_content',
            'created_at',
            'updated_at',
        )
        read_only_fields = ('id', 'created_at', 'updated_at')

    def get_decrypted_content(self, obj):
        service = EncryptionService()
        return service.decrypt(obj.encrypted_content)

    @transaction.atomic
    def create(self, validated_data):
        content = validated_data.pop('content')
        user = self.context['request'].user

        service = EncryptionService()
        encrypted_content = service.encrypt(content)

        note = Note.objects.create(
            owner=user,
            encrypted_content=encrypted_content,
            **validated_data
        )

        # Create owner permission entry
        NotePermission.objects.create(
            note=note,
            user=user,
            role='owner'
        )

        return note

    @transaction.atomic
    def update(self, instance, validated_data):
        content = validated_data.pop('content', None)

        if content:
            service = EncryptionService()
            instance.encrypted_content = service.encrypt(content)

        instance.title = validated_data.get('title', instance.title)
        instance.save()

        return instance


class NotePermissionSerializer(serializers.ModelSerializer):
    user_email = serializers.ReadOnlyField(source='user.email')

    class Meta:
        model = NotePermission
        fields = ('id', 'user', 'user_email', 'role')
        read_only_fields = ('id', 'user_email')
