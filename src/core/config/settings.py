from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

load_dotenv()


class Settings(BaseSettings):
    """
    Настройки приложения, загружаемые из переменных окружения.

    Все настройки читаются из файла .env или переменных окружения.
    Использует Pydantic Settings для валидации и загрузки конфигурации.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )
    DB_NAME: str = ""
    DB_USER: str = ""
    DB_PASSWORD: str = ""
    DB_HOST: str = ""
    DB_PORT: int = 0
    RABBIT_HOST: str = ""
    RABBIT_PORT: int = 0
    RABBIT_USER: str = ""
    RABBIT_PASSWORD: str = ""
    RABBIT_VHOST: str = ""

    @property
    def DATABASE_URL(self) -> str:
        """
        Формирует URL для асинхронного подключения к PostgreSQL.

        Returns:
            Строка подключения в формате postgresql+asyncpg://
        """
        return (
            f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASSWORD}@"
            f"{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        )

    @property
    def DATABASE_URL_SYNC(self) -> str:
        """
        Формирует URL для синхронного подключения к PostgreSQL.

        Используется для миграций Alembic и инициализации БД.

        Returns:
            Строка подключения в формате postgresql://
        """
        return (
            f"postgresql://{self.DB_USER}:{self.DB_PASSWORD}@"
            f"{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        )


settings = Settings()
