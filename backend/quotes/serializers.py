from rest_framework import serializers

from .models import Estimate, QuoteRequest, Service


class ServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = ("id", "name", "description", "base_price", "base_days")


class EstimateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Estimate
        fields = ("price", "days", "scope", "updated_at")


class QuoteSerializer(serializers.ModelSerializer):
    service = serializers.PrimaryKeyRelatedField(queryset=Service.objects.filter(is_active=True))
    estimate = EstimateSerializer(read_only=True)

    class Meta:
        model = QuoteRequest
        fields = ("id", "service", "title", "description", "status", "estimate", "created_at")
        read_only_fields = ("status", "created_at")
