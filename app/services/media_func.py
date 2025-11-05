import os
import uuid
from datetime import datetime
from typing import Dict

from supabase import create_client
from supabase._sync.client import SyncClient  # noqa
from werkzeug.datastructures import FileStorage

from app.services.errors import file_exception


def get_supabase_client() -> SyncClient:
    """
    создает клиент supabase
    :return: клиент supabase
    """

    supabase_url = os.getenv("SUPABASE_URL")
    supabase_api = os.getenv("SUPABASE_API")

    return create_client(supabase_url, supabase_api)


def upload_file_to_supabase(file: FileStorage, bucket_name="twitter-like-media") -> str:
    """
    Загрузка и возврат публичного юрл картнки для загрузки в БД
    :param file: файл
    :param bucket_name: Название бакета в supabase
    :return: публичный юрл
    """
    supabase = get_supabase_client()

    file_extension = file.filename.split(".")[-1]  # noqa

    filename = "{}-{}.{}".format(
        datetime.now().strftime("%Y%m%d-%H%M%S"), uuid.uuid4().hex, file_extension
    )

    file_content = file.read()

    supabase.storage.from_(bucket_name).upload(
        file=file_content,
        path=filename,
        file_options={"content-type": f"image/{file_extension}"},
    )

    pub_url = supabase.storage.from_(bucket_name).get_public_url(filename)

    return pub_url


def validate_file(file: FileStorage) -> Dict:
    """
    Проверка файла
    :param file: файл для проверки
    :return: результат проверки
    """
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
