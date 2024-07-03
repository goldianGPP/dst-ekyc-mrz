from rest_framework import generics
from rest_framework import status
from rest_framework.response import Response
from .services.ocr_service import OcrService


class OcrMrzView(generics.CreateAPIView):
    def post(self, request, *args, **kwargs):
        request_body = request.data
        ocr_service = OcrService(request_body.get("image1"))
        result = ocr_service.perform_ocr_mrz(request_body.get("language"))

        if result:
            return Response(result, status=status.HTTP_200_OK)
        else:
            return Response({"error": "failed"}, status=status.HTTP_400_BAD_REQUEST)
