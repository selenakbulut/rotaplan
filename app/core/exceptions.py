class AppError(Exception):
    status_code: int = 400
    message: str = "İşlem gerçekleştirilemedi."

    def __init__(self, message: str | None = None) -> None:
        self.message = message or self.message
        super().__init__(self.message)

class ConflictError(AppError):
    status_code = 409

class EmailAlreadyExistsError(ConflictError):
    message = "Bu e-posta adresiyle kayıtlı bir kullanıcı zaten var."
