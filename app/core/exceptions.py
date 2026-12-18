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

class NotFoundError(AppError):
    status_code = 404
    message = "Kaynak bulunamadı."

class UnprocessableError(AppError):
    status_code = 422

class TripNotFoundError(NotFoundError):
    message = "Gezi bulunamadı."

class InvalidTripDatesError(UnprocessableError):
    message = "Bitiş tarihi başlangıç tarihinden önce olamaz."

class PlaceNotFoundError(NotFoundError):
    message = "Mekan bulunamadı."

class VisitDateOutOfRangeError(UnprocessableError):
    message = "Ziyaret tarihi gezinin tarih aralığında olmalıdır."

class VisitTimeWithoutDateError(UnprocessableError):
    message = "Ziyaret saati için ziyaret tarihi de girilmelidir."

class TripDatesConflictError(ConflictError):
    message = (
        "Yeni tarih aralığının dışında kalan mekânlar var. "
        "Önce bu mekânları silin, başka bir güne taşıyın ya da tarihlerini kaldırın."
    )