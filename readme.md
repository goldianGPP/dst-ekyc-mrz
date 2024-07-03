# Install
pip install -r requirements.txt

# Catatan

klo ada error ubah logging di file 'settings.py' di dalam 'main' folder

hapus atau di comment code ini :
```py
#ini berada di 'dst_ekyc_mrz/services/ocr_service.py
current_timestamp = time.time()
formatted_time = datetime.fromtimestamp(current_timestamp).strftime('%Y_%m_%d_%H_%M_%S')
self.storageService.put_object(self.image, self.bucket_id, f"image_{formatted_time}.jpeg")
```
