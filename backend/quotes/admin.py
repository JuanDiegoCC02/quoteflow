from django.contrib import admin

from .models import Estimate, QuoteRequest, Service

admin.site.register(Service)
admin.site.register(Estimate)


@admin.register(QuoteRequest)
class QuoteAdmin(admin.ModelAdmin):
    list_display = ("title", "client", "service", "status", "created_at")
    list_filter = ("status",)
