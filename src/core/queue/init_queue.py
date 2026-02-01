from typing import Callable

import pika  # type: ignore

from src.core.config.settings import settings


class QueueManager:
    """Менеджер для работы с очередью RabbitMQ."""

    def __init__(self):
        """Инициализация менеджера очереди."""
        self._connection = None
        self._channel = None

    def connect(self) -> None:
        """Создать соединение с RabbitMQ."""
        if self._connection and not self._connection.is_closed:
            return

        credentials = pika.PlainCredentials(
            settings.RABBIT_USER,
            settings.RABBIT_PASSWORD,
        )

        parameters = pika.ConnectionParameters(
            host=settings.RABBIT_HOST,
            port=settings.RABBIT_PORT,
            virtual_host=settings.RABBIT_VHOST,
            credentials=credentials,
            heartbeat=600,
        )

        self._connection = pika.BlockingConnection(parameters)
        self._channel = self._connection.channel()

    @property
    def channel(self):
        """Получить канал RabbitMQ с проверкой соединения."""
        if not self._connection or self._connection.is_closed:
            raise RuntimeError("RabbitMQ not connected")

        if not self._channel or self._channel.is_closed:
            self._channel = self._connection.channel()

        return self._channel

    def declare_queue(self, queue: str, durable: bool = True) -> None:
        """Объявить очередь в RabbitMQ."""
        self.channel.queue_declare(
            queue=queue,
            durable=durable,
        )

    def publish(self, queue: str, message: str) -> None:
        """Опубликовать сообщение в очередь."""
        self.channel.basic_publish(
            exchange="",
            routing_key=queue,
            body=message.encode(),
            properties=pika.BasicProperties(
                delivery_mode=2,
            ),
        )

    def consume(
        self,
        queue: str,
        callback: Callable,
        auto_ack: bool = False,
    ) -> None:
        """Подписаться на получение сообщений из очереди."""
        self.channel.basic_consume(
            queue=queue,
            on_message_callback=callback,
            auto_ack=auto_ack,
        )

    def start_consuming(self) -> None:
        """Начать потребление сообщений из очереди (блокирующий вызов)."""
        self.channel.start_consuming()

    def stop_consuming(self) -> None:
        """Остановить потребление сообщений."""
        if self._channel and self._channel.is_open:
            self._channel.stop_consuming()

    def close(self) -> None:
        """Закрыть соединение с RabbitMQ."""
        if self._channel and self._channel.is_open:
            self._channel.close()

        if self._connection and self._connection.is_open:
            self._connection.close()
