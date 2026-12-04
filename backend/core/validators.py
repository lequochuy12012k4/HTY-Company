import os
import zipfile
import re
from rest_framework import serializers
from django.core.exceptions import ValidationError as DjangoValidationError

MAX_FILE_SIZE_MB = 20
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".xlsx", ".txt", ".md", ".csv"}

def validate_document_file(uploaded_file):
    # 1. Kiểm tra dung lượng
    if uploaded_file.size > MAX_FILE_SIZE_BYTES:
        raise serializers.ValidationError(
            f"Dung lượng file không được vượt quá {MAX_FILE_SIZE_MB}MB."
        )

    # 2. Kiểm tra phần mở rộng
    _, ext = os.path.splitext(uploaded_file.name)
    ext = ext.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise serializers.ValidationError(
            f"Định dạng '{ext}' không được hỗ trợ. Chỉ cho phép: {', '.join(sorted(ALLOWED_EXTENSIONS))}"
        )

    # 3. Kiểm tra Magic Bytes thực tế bên trong file (chống giả mạo đuôi file)
    try:
        uploaded_file.seek(0)
        header = uploaded_file.read(4096)

        if ext == ".pdf":
            if not header.startswith(b"%PDF-"):
                raise serializers.ValidationError("File PDF không hợp lệ hoặc bị giả mạo định dạng.")

        elif ext in (".docx", ".xlsx"):
            if not header.startswith(b"PK\x03\x04"):
                raise serializers.ValidationError(f"File {ext} không hợp lệ.")
            uploaded_file.seek(0)
            try:
                with zipfile.ZipFile(uploaded_file) as zf:
                    names = set(zf.namelist())
                    if ext == ".docx" and "word/document.xml" not in names:
                        raise serializers.ValidationError("File .docx không đúng cấu trúc Word.")
                    if ext == ".xlsx" and "xl/workbook.xml" not in names:
                        raise serializers.ValidationError("File .xlsx không đúng cấu trúc Excel.")
            except zipfile.BadZipFile:
                raise serializers.ValidationError(f"File {ext} bị hỏng hoặc không đúng định dạng.")

        elif ext in (".txt", ".md", ".csv"):
            if b"\x00" in header:
                raise serializers.ValidationError("File văn bản chứa ký tự nhị phân không hợp lệ.")
            try:
                header.decode("utf-8")
            except UnicodeDecodeError:
                raise serializers.ValidationError("File văn bản phải dùng bảng mã UTF-8.")
    finally:
        uploaded_file.seek(0)
    return uploaded_file

class StrongPasswordValidator:
    def validate(self, password, user=None):
        errors = []

        if len(password) < 8 or len(password) > 16:
            errors.append("Mật khẩu phải có độ dài từ 8 đến 16 ký tự.")

        if re.search(r"\s", password):
            errors.append("Mật khẩu không được chứa khoảng trắng.")

        if not re.search(r"[A-Z]", password):
            errors.append("Mật khẩu phải có ít nhất 1 chữ cái in hoa (A-Z).")

        if not re.search(r"[a-z]", password):
            errors.append("Mật khẩu phải có ít nhất 1 chữ cái in thường (a-z).")

        if not re.search(r"\d", password):
            errors.append("Mật khẩu phải có ít nhất 1 chữ số (0-9).")

        if not re.search(r"[^A-Za-z0-9\s]", password):
            errors.append("Mật khẩu phải có ít nhất 1 ký hiệu đặc biệt (ví dụ: @, #, $, !, _...).")

        if user and getattr(user, "username", None):
            username_lower = user.username.strip().lower()
            pwd_lower = password.lower()
            if username_lower and (
                pwd_lower == username_lower
                or (len(username_lower) >= 4 and username_lower in pwd_lower)
            ):
                errors.append("Mật khẩu không được trùng hoặc chứa tên người dùng (username).")

        if errors:
            raise DjangoValidationError(errors)

    def get_help_text(self):
        return (
            "Mật khẩu dài 8-16 ký tự, không trùng username, gồm ít nhất "
            "1 chữ hoa, 1 chữ thường, 1 số và 1 ký hiệu đặc biệt."
        )