"""Lỗi xác thực dùng bởi JWT provider và API."""


class AuthenticationError(Exception):
    """Token thiếu, không hợp lệ, hết hạn hoặc sai loại."""


class UseCaseError(Exception):
    """Lỗi nghiệp vụ được adapter HTTP chuyển thành phản hồi tương ứng."""

    def __init__(self, status_code: int, detail: str):
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


class ProcedureError(Exception):
    """Lỗi khi thực thi một thủ tục lưu trữ."""

    def __init__(self, details: tuple):
        super().__init__("Không thực thi được thủ tục lưu trữ")
        self.details = details


class ProcedureIntegrityError(ProcedureError):
    """Vi phạm ràng buộc dữ liệu khi thực thi thủ tục."""
