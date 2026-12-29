import mimetypes
from urllib.parse import urljoin

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.storage import Storage
from django.utils.deconstruct import deconstructible
from django.utils.encoding import filepath_to_uri

from blogs.models import StoredMedia


@deconstructible
class DatabaseStorage(Storage):
    """Store uploaded media files in the configured SQL database."""

    def _normalize_name(self, name):
        return str(name).replace("\\", "/").lstrip("/")

    def _open(self, name, mode="rb"):
        normalized = self._normalize_name(name)
        media = StoredMedia.objects.get(name=normalized)
        return ContentFile(bytes(media.data), name=normalized)

    def _save(self, name, content):
        normalized = self._normalize_name(name)
        if hasattr(content, "seek"):
            content.seek(0)
        raw = content.read()
        content_type = (
            getattr(content, "content_type", None)
            or mimetypes.guess_type(normalized)[0]
            or "application/octet-stream"
        )
        StoredMedia.objects.update_or_create(
            name=normalized,
            defaults={
                "data": raw,
                "size": len(raw),
                "content_type": content_type,
            },
        )
        return normalized

    def exists(self, name):
        normalized = self._normalize_name(name)
        return StoredMedia.objects.filter(name=normalized).exists()

    def delete(self, name):
        normalized = self._normalize_name(name)
        StoredMedia.objects.filter(name=normalized).delete()

    def size(self, name):
        normalized = self._normalize_name(name)
        return StoredMedia.objects.values_list("size", flat=True).get(name=normalized)

    def url(self, name):
        normalized = self._normalize_name(name)
        return urljoin(settings.MEDIA_URL, filepath_to_uri(normalized))
