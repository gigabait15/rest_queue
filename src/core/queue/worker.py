import asyncio
import json
import logging

from src.core.queue.init_queue import QueueManager
from src.core.queue.proccess_task import process_task

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def callback(ch, method, properties, body):
    """
    Обработчик сообщений из очереди RabbitMQ.

    Вызывается при получении нового сообщения из очереди. Парсит JSON,
    запускает обработку задачи и подтверждает или отклоняет сообщение.

    Args:
        ch: Канал RabbitMQ
        method: Метод доставки сообщения
        properties: Свойства сообщения
        body: Тело сообщения (JSON строка)

    Примечания:
        - При успешной обработке отправляет basic_ack
        - При ошибке парсинга JSON отправляет basic_nack без requeue
        - При ошибке обработки отправляет basic_nack с requeue=True
    """
    try:
        message = json.loads(body)
        logger.info(f"Received: {message}")
        logger.info("Processing...")

        # Запускаем асинхронную обработку задачи
        asyncio.run(process_task(message))

        ch.basic_ack(delivery_tag=method.delivery_tag)
        logger.info("Done")

    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON: {e}")
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
    except Exception as e:
        logger.error(f"Processing error: {e}", exc_info=True)
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)


def main():
    """
    Основная функция воркера.

    Инициализирует подключение к RabbitMQ, объявляет очередь "tasks",
    подписывается на получение сообщений и начинает их обработку.
    Обрабатывает KeyboardInterrupt для корректного завершения.
    """
    qm = QueueManager()
    qm.connect()
    qm.declare_queue("tasks")
    qm.consume("tasks", callback)

    logger.info("Worker started...")
    try:
        qm.start_consuming()
    except KeyboardInterrupt:
        logger.info("Worker stopped by user")
    finally:
        qm.close()


if __name__ == "__main__":
    main()
