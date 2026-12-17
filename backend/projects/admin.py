from django.contrib import admin

from .models import Message, Milestone, Project

admin.site.register([Project, Milestone, Message])
