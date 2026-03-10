import logging

logger = logging.getLogger(__name__)


class NotificationService:
    def notify(self, message: str) -> None:
        logger.info('Notification: %s', message)
