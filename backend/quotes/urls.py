from django.urls import path
from rest_framework.routers import SimpleRouter

from .views import QuoteViewSet, ServiceList

router = SimpleRouter()
router.register("quotes", QuoteViewSet, basename="quote")

urlpatterns = [path("services/", ServiceList.as_view()), *router.urls]
