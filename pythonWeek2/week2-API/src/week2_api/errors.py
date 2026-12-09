class error(Exception):
    """Error that an API sends to the client"""

    def __init__(self, status_code: int, code: str, message: str) -> str:
        super().__init__(message)
        self.status_code = status_code
        self.code = code
        self.message = message
