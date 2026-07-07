from rest_framework import serializers


class MapsSerializer(serializers.Serializer):
    
    message = serializers.CharField(
    required=False,
    allow_blank=True,
    allow_null=True
    )