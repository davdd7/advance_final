#Использовать os.environ

import os
from supabase import create_client, Client
from datetime import datetime
import uuid
from io import BytesIO


def get_supabase_client():
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_api = os.getenv("SUPABASE_API")

    return create_client(supabase_url, supabase_api)

def upload_file_to_supabase(file, bucket_name="twitter-like-media"):
    supabase = get_supabase_client()
    
    # file_extension = file.filename.split('.')[-1]
    file_extension = "pngtree-landscape-jpg-wallpapers-free-download-image_2573540.jpg"
    filename = f"{datetime.now().strftime('%Y%m%d-%H%M%S')} - {uuid.uuid4().hex}.{file_extension}"

    file_content = file.read()

    res = supabase.storage.from_(bucket_name).upload(
      file=file_content,
      path=filename,
      file_options={
        "content-type": f"image/{file_extension}"
      }
    )

    pub_url = supabase.storage.from_(bucket_name).get_public_url(filename)

    return pub_url


with open("app/services/pngtree-landscape-jpg-wallpapers-free-download-image_2573540.jpg", "rb") as fi:
    file_cont = BytesIO(fi.read())

print(upload_file_to_supabase(file=file_cont))
