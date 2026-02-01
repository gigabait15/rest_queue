from __future__ import annotations

import logging

import psycopg2

from src.core.config.settings import settings

logger = logging.getLogger(__name__)


def ensure_db_exists() -> bool:
    """
    Проверяет существование базы данных и создает её, если необходимо.

    Подключается к PostgreSQL серверу и проверяет наличие базы данных
    с именем из настроек. Если база данных не существует, создает её.

    Returns:
        True если база данных существует или была успешно создана

    Raises:
        psycopg2.Error: При ошибке подключения к PostgreSQL или создания БД
    """
    logger.info(
        f"Connecting to PostgreSQL server at {settings.DB_HOST}:{settings.DB_PORT} "
        f"as user {settings.DB_USER}"
    )

    try:
        conn = psycopg2.connect(
            dbname="postgres",
            host=settings.DB_HOST,
            port=settings.DB_PORT,
            user=settings.DB_USER,
            password=settings.DB_PASSWORD,
        )
        conn.autocommit = True
        logger.info("Successfully connected to PostgreSQL server")
    except psycopg2.Error as e:
        logger.error(f"Failed to connect to PostgreSQL server: {e}")
        raise

    try:
        with conn.cursor() as cur:
            logger.info(f"Checking if database '{settings.DB_NAME}' exists")
            cur.execute(
                "SELECT 1 FROM pg_database WHERE datname = %s",
                (settings.DB_NAME,),
            )
            exists = cur.fetchone() is not None

            if not exists:
                logger.info(
                    f"Database '{settings.DB_NAME}' does not exist, creating it..."
                )
                cur.execute(f'CREATE DATABASE "{settings.DB_NAME}"')
                logger.info(f"Database '{settings.DB_NAME}' created successfully")
            else:
                logger.info(f"Database '{settings.DB_NAME}' already exists")

            return True
    except psycopg2.Error as e:
        logger.error(f"Error while ensuring database exists: {e}")
        raise
    finally:
        conn.close()
        logger.debug("Connection to PostgreSQL server closed")
