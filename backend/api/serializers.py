from rest_framework import serializers


class MapsSerializer(serializers.Serializer):
    
    destination = serializers.CharField(max_length=100)