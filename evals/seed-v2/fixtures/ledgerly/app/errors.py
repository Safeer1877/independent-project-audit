class HttpError(Exception):
    status = 500

    def __init__(self, message=""):
        super().__init__(message)
        self.message = message


class BadRequest(HttpError):
    status = 400


class Forbidden(HttpError):
    status = 403


class NotFound(HttpError):
    status = 404
