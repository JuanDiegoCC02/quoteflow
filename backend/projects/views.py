from django.shortcuts import get_object_or_404
from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle

from accounts.permissions import IsAdminRole, is_admin

from .models import Message, Milestone, Project


class MilestoneSerializer(serializers.ModelSerializer):
    class Meta:
        model = Milestone
        fields = ("id", "title", "done")


class MessageSerializer(serializers.ModelSerializer):
    author = serializers.EmailField(source="author.email", read_only=True)

    class Meta:
        model = Message
        fields = ("id", "author", "body", "created_at")


class ProjectSerializer(serializers.ModelSerializer):
    title = serializers.CharField(source="quote.title")
    milestones = MilestoneSerializer(many=True)

    class Meta:
        model = Project
        fields = ("id", "title", "milestones", "created_at")


class ProjectViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ProjectSerializer
    throttle_scope = "messages"

    def get_queryset(self):
        projects = Project.objects.select_related("quote").prefetch_related("milestones")
        return projects if is_admin(self.request.user) else projects.filter(quote__client=self.request.user)

    def get_throttles(self):
        sending = self.action == "messages" and self.request.method == "POST"
        return [ScopedRateThrottle()] if sending else []

    @action(detail=True, methods=["get", "post"])
    def messages(self, request, pk=None):
        project = self.get_object()
        if request.method == "POST":
            serializer = MessageSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save(project=project, author=request.user)
            return Response(serializer.data, status=201)
        page = self.paginate_queryset(project.messages.select_related("author"))
        return self.get_paginated_response(MessageSerializer(page, many=True).data)

    @action(detail=True, methods=["post"], permission_classes=[IsAdminRole])
    def milestones(self, request, pk=None):
        serializer = MilestoneSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(project=self.get_object())
        return Response(serializer.data, status=201)

    @action(detail=True, methods=["patch"], permission_classes=[IsAdminRole],
            url_path=r"milestones/(?P<milestone_id>\d+)")
    def update_milestone(self, request, pk=None, milestone_id=None):
        milestone = get_object_or_404(self.get_object().milestones, pk=milestone_id)
        serializer = MilestoneSerializer(milestone, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
