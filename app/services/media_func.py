import os
from supabase import create_client

from datetime import datetime
import uuid

from app.services.errors import file_exception


def get_supabase_client():

    supabase_url = os.getenv("SUPABASE_URL")
    supabase_api = os.getenv("SUPABASE_API")

    return create_client(supabase_url, supabase_api)


def upload_file_to_supabase(file, bucket_name="twitter-like-media"):
    supabase = get_supabase_client()

    file_extension = file.filename.split(".")[-1]

    filename = "{}-{}.{}".format(
        datetime.now().strftime("%Y%m%d-%H%M%S"), uuid.uuid4().hex, file_extension
    )

    file_content = file.read()

    res = supabase.storage.from_(bucket_name).upload(
        file=file_content,
        path=filename,
        file_options={"content-type": f"image/{file_extension}"},
    )

    pub_url = supabase.storage.from_(bucket_name).get_public_url(filename)

    return pub_url


def validate_file(file):
    try:
        if file.filename == "" or "." not in file.filename:
            return file_exception("No file")

        allowed_extensions = ["jpg", "jpeg", "png", "bmp"]
        file_extension = file.filename.split(".")[-1]
        if file_extension not in allowed_extensions:
            return file_exception(
                "File must be image with *.jpg, *.jpeg, *.png, *.bmp formats"
            )

        max_file_size = int(os.getenv("MAX_FILE_SIZE")) * 1024 * 1024
        current_pos = file.tell()
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(current_pos)

        if file_size > max_file_size:
            return file_exception(
                "Max file size {}Mb".format(os.getenv("MAX_FILE_SIZE"))
            )

        return {"result": True}
    except Exception as e:
        return {
            "result": False,
            "error_type": type(e).__name__,
            "error_message": str(e),
        }
