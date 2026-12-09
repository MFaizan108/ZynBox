"""Serializers for the Social Media Video Downloader API."""
from rest_framework import serializers

from .models import DownloadHistory
from .services import DownloaderError, detect_supported_platform


class ExtractRequestSerializer(serializers.Serializer):
    url = serializers.URLField(
        max_length=2000,
        help_text="Public video URL from YouTube, TikTok, Instagram, Facebook, X/Twitter, Pinterest, or Reddit.",
    )
    prefer_no_watermark = serializers.BooleanField(
        default=True,
        required=False,
        help_text="When supported (e.g. TikTok), filter out watermarked streams.",
    )
    include_audio_only = serializers.BooleanField(
        default=True,
        required=False,
        help_text="Include audio-only stream formats (e.g. m4a/opus) in the response.",
    )

    def validate_url(self, value: str) -> str:
        try:
            detect_supported_platform(value)
        except DownloaderError as exc:
            raise serializers.ValidationError(exc.message) from exc
        return value.strip()


class MediaFormatSerializer(serializers.Serializer):
    source_url = serializers.URLField(required=False, allow_blank=True)
    format_id = serializers.CharField()
    ext = serializers.CharField()
    resolution = serializers.CharField()
    quality_tier = serializers.IntegerField(default=0)
    stream_kind = serializers.CharField()
    format_label = serializers.CharField()
    width = serializers.IntegerField(allow_null=True)
    height = serializers.IntegerField(allow_null=True)
    fps = serializers.FloatField(allow_null=True)
    tbr_kbps = serializers.FloatField(allow_null=True)
    filesize_bytes = serializers.IntegerField(allow_null=True)
    filesize_human = serializers.CharField(allow_null=True)
    vcodec = serializers.CharField()
    acodec = serializers.CharField()
    has_video = serializers.BooleanField()
    has_audio = serializers.BooleanField()
    can_merge_audio = serializers.BooleanField(default=False)
    audio_url = serializers.URLField(allow_null=True, required=False)
    audio_format_id = serializers.CharField(allow_null=True, required=False)
    merge_format_spec = serializers.CharField(allow_null=True, required=False)
    is_watermarked = serializers.BooleanField()
    protocol = serializers.CharField()
    download_url = serializers.URLField()


class ExtractResponseSerializer(serializers.Serializer):
    platform = serializers.CharField()
    source_url = serializers.URLField()
    id = serializers.CharField()
    title = serializers.CharField()
    uploader = serializers.CharField()
    duration_seconds = serializers.IntegerField(allow_null=True)
    thumbnail = serializers.CharField(allow_blank=True)
    watermark_removed = serializers.BooleanField()
    ffmpeg_available = serializers.BooleanField(default=False)
    best_video_url = serializers.URLField(allow_null=True)
    best_audio_url = serializers.URLField(allow_null=True)
    video_formats = MediaFormatSerializer(many=True)
    audio_formats = MediaFormatSerializer(many=True)
    http_headers = serializers.DictField()
    cached = serializers.BooleanField(default=False)


class DownloadHistorySerializer(serializers.ModelSerializer):
    platform_label = serializers.CharField(source="get_platform_display", read_only=True)

    class Meta:
        model = DownloadHistory
        fields = (
            "id",
            "url",
            "title",
            "thumbnail_url",
            "platform",
            "platform_label",
            "created_at",
        )
        read_only_fields = fields
