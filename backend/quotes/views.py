from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import generics, mixins, permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle

from accounts.permissions import IsAdminRole, is_admin
from projects.models import Project

from .ai import build_draft
from .models import Estimate, QuoteRequest, Service
from .serializers import EstimateSerializer, QuoteSerializer, ServiceSerializer


class ServiceList(generics.ListAPIView):
    queryset = Service.objects.filter(is_active=True).order_by("id")
    serializer_class = ServiceSerializer
    permission_classes = [permissions.AllowAny]


class QuoteViewSet(mixins.CreateModelMixin, viewsets.ReadOnlyModelViewSet):
    serializer_class = QuoteSerializer
    throttle_scopes = {"create": "quotes", "preview": "ai"}

    def get_throttles(self):
        self.throttle_scope = self.throttle_scopes.get(self.action)
        return [ScopedRateThrottle()] if self.throttle_scope else []

    def get_queryset(self):
        quotes = QuoteRequest.objects.select_related("estimate")
        return quotes if is_admin(self.request.user) else quotes.filter(client=self.request.user)

    def perform_create(self, serializer):
        serializer.save(client=self.request.user)

    def locked_quote(self):
        quote = get_object_or_404(self.get_queryset().select_related(None), pk=self.kwargs["pk"])
        return QuoteRequest.objects.select_for_update().get(pk=quote.pk)

    @action(detail=True, methods=["post"], permission_classes=[IsAdminRole])
    @transaction.atomic
    def estimate(self, request, pk=None):
        quote = self.locked_quote()
        if quote.status == QuoteRequest.Status.ACCEPTED:
            return Response({"detail": "Quote already accepted."}, status=409)
        serializer = EstimateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        Estimate.objects.update_or_create(quote=quote, defaults=serializer.validated_data)
        quote.status = QuoteRequest.Status.ESTIMATED
        quote.save(update_fields=["status"])
        return Response(self.get_serializer(quote).data)

    @action(detail=True, methods=["post"])
    @transaction.atomic
    def accept(self, request, pk=None):
        quote = self.locked_quote()
        if quote.client != request.user:
            return Response({"detail": "Only the client can accept."}, status=403)
        if quote.status != QuoteRequest.Status.ESTIMATED:
            return Response({"detail": "Quote is not ready to be accepted."}, status=409)
        quote.status = QuoteRequest.Status.ACCEPTED
        quote.save(update_fields=["status"])
        project = Project.objects.create(quote=quote)
        return Response({"project_id": project.id}, status=201)

    @action(detail=False, methods=["post"])
    def preview(self, request):
        """Non-binding AI estimate for a request that is not saved yet."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        return Response(build_draft(data["service"], data["title"], data["description"]))

    @action(detail=True, methods=["post"], permission_classes=[IsAdminRole])
    def suggest(self, request, pk=None):
        """AI draft for the admin. Nothing is saved: the admin reviews it, then posts /estimate/."""
        quote = self.get_object()
        return Response(build_draft(quote.service, quote.title, quote.description))
