import os
from werkzeug.utils import secure_filename


def save_uploaded_file(file_storage, dest_dir):
    os.makedirs(dest_dir, exist_ok=True)
    filename = secure_filename(file_storage.filename or "")
    if not filename:
        return None
    path = os.path.join(dest_dir, filename)
    file_storage.save(path)
    return path
