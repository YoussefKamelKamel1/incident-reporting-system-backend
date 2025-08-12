from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Notification(models.Model):
    sender = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sent_notifications',
        null=True,
        blank=True,
        help_text='Optional user who triggered the notification.'
    )
    recipient = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='notifications',
        help_text='User receiving the notification.'
    )
    title = models.CharField(
        max_length=255,
        help_text='Short summary of the notification.'
    )
    message = models.TextField(
        help_text='Detailed notification text.'
    )
    url = models.URLField(
        blank=True, 
        null=True, 
        help_text='Optional link for more details.'
    )
    is_read = models.BooleanField(
        default=False,
        help_text='Indicates if notification has been read.'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text='Time when the notification was created.'
    )

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Notification'
        verbose_name_plural = 'Notifications'

    def __str__(self):
        # CustomUser now uses email as identifier along with role, so you can choose the formatting you prefer.
        return f"{self.title} for {self.recipient.email}"
