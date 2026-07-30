from backend.app.schemas.common import APIModel


class RootResponse(APIModel):
    application: str
    version: str
    environment: str
    documentation_url: str | None
