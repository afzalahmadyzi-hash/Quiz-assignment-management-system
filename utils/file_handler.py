import os
import uuid
from werkzeug.utils import secure_filename
from flask import current_app

ALLOWED_EXTENSIONS = {'pdf', 'docx'}

def allowed_file(filename):
    """Check if the provided file has an approved extension."""
    if not filename or '.' not in filename:
        return False
    ext = filename.rsplit('.', 1)[1].lower()
    return ext in ALLOWED_EXTENSIONS

def save_upload(file_storage, subfolder='submissions', custom_prefix=''):
    """
    Saves an uploaded file safely:
    - Sanitizes the filename using secure_filename
    - Prepends unique identifier or custom prefix
    - Places the file in the designated subfolder (assignments, quizzes, submissions)
    - Returns the relative path for database storage
    """
    if not file_storage or file_storage.filename == '':
        return None

    raw_filename = secure_filename(file_storage.filename)
    if not allowed_file(raw_filename):
        raise ValueError("File type not allowed. Please upload a PDF or DOCX file.")

    ext = raw_filename.rsplit('.', 1)[1].lower()
    base_name = raw_filename.rsplit('.', 1)[0]
    
    unique_suffix = uuid.uuid4().hex[:8]
    if custom_prefix:
        safe_prefix = "".join(c for c in custom_prefix if c.isalnum() or c in ('_', '-'))
        filename = f"{safe_prefix}_{base_name}_{unique_suffix}.{ext}"
    else:
        filename = f"{base_name}_{unique_suffix}.{ext}"

    target_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], subfolder)
    os.makedirs(target_dir, exist_ok=True)

    absolute_path = os.path.join(target_dir, filename)
    file_storage.save(absolute_path)

    # Return relative storage path (e.g. 'submissions/student1_assignment_abc.pdf')
    return os.path.join(subfolder, filename).replace('\\', '/')

def delete_upload(relative_path):
    """Safely deletes an uploaded file if it exists."""
    if not relative_path:
        return
    upload_folder = current_app.config['UPLOAD_FOLDER']
    abs_path = os.path.abspath(os.path.join(upload_folder, relative_path))
    # Path traversal protection
    if not abs_path.startswith(os.path.abspath(upload_folder)):
        return
    if os.path.exists(abs_path):
        try:
            os.remove(abs_path)
        except OSError:
            pass
