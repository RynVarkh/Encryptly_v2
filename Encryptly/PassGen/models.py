from django.db import models

class PasswordEntry(models.Model):
    app_name = models.CharField(max_length=200, help_text="Name of the App or Website")
    username = models.CharField(max_length=200, blank=True, null=True, help_text="Username or Email")
    password = models.TextField(help_text="Encrypted password")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.app_name

    class Meta:
        ordering = ['-created_at']
