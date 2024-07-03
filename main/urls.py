from django.urls import path, include

urlpatterns = [
    path('api/', include('dst_ekyc_mrz.urls')),
]