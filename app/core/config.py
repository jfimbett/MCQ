from functools import lru_cache
from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    database_url: str = Field(
        default="postgresql+psycopg://mcq_user:mcq_pass@localhost:5432/mcq_db",
        alias="DATABASE_URL",
    )
    instructor_admin_key: str = Field(default="change-me-secret", alias="INSTRUCTOR_ADMIN_KEY")

    session_code_length: int = Field(default=5, alias="SESSION_CODE_LENGTH")
    speed_bonus_max: int = Field(default=500, alias="SPEED_BONUS_MAX")
    default_base_score: int = Field(default=1000, alias="DEFAULT_BASE_SCORE")
    answer_window_seconds: int = Field(default=25, alias="ANSWER_WINDOW_SECONDS")
    allow_answer_change: bool = Field(default=True, alias="ALLOW_ANSWER_CHANGE")
    name_suggestion_limit: int = Field(default=3, alias="NAME_SUGGESTION_LIMIT")
    join_lock_after_seconds: int = Field(default=0, alias="JOIN_LOCK_AFTER_SECONDS")

    class Config:
        env_file = ".env"
        case_sensitive = False

@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()  # type: ignore
