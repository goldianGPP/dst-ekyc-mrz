from django.urls import path
from .views import OcrMrzView

mapping = "v1/passport"
urlpatterns = [
    path(f"{mapping}", OcrMrzView.as_view(), name='mrz-object'),
]