# global exception handler tarafından yakalanıp HTTP yanıtına dönüstürülürler. (main.py)

class AppError(Exception):
    status_code: int = 400
    message: str = "İşlem gerçekleştirilemedi."
    headers: dict[str, str] | None = None

    def __init__(self, message: str | None = None) -> None:
        self.message = message or self.message
        super().__init__(self.message)

class ConflictError(AppError):
    status_code = 409

class UnauthorizedError(AppError):
    status_code = 401
    message = "Kimlik doğrulanamadı."
    headers = {"WWW-Authenticate": "Bearer"}

class ForbiddenError(AppError):
    status_code = 403
    message = "Bu işlem için yetkiniz yok."

class EmailAlreadyExistsError(ConflictError):
    message = "Bu e-posta adresiyle kayıtlı bir kullanıcı zaten var."

class InvalidCredentialsError(UnauthorizedError):
    message = "E-posta veya şifre hatalı."

class InvalidAuthTokenError(UnauthorizedError):
    message = "Geçersiz ya da süresi dolmuş token."

class InactiveUserError(ForbiddenError):
    message = "Bu hesap devre dışı bırakılmış."
