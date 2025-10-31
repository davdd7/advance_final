from functools import wraps

from flask import jsonify

def full_error_catch(f):
    @wraps(f)
    def decorator(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except Exception as e:
            return jsonify(
                {
                    "result": False,
                    "error_type": type(e).__name__,
                    "error_message": str(e)
                }
            ), 500
    return decorator


def file_exception(err_msg):
    return {
            "result": False,
            "error_type": "FileException",
            "error_message": err_msg
        }