from pydantic import BaseModel, ConfigDict


class SpotifyUser(BaseModel):
    id: str
    display_name: str
    email: str | None
    country: str | None
    product: str | None
    image_url: str | None
    followers: int
    model_config = ConfigDict(frozen=True)


class OAuthToken(BaseModel):
    access_token: str
    token_type: str
    expires_at: float
    refresh_token: str | None = None
    scope: str = ""

    model_config = ConfigDict(frozen=True)
