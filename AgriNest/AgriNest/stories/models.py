from django.db import models
from django.conf import settings  # ✅ Use this instead of importing User directly

class Story(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField(default='Default Content')  # ✅ Default content for existing rows
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,  # ✅ reference to your custom user model
        on_delete=models.CASCADE,
        related_name='stories',
        default=1  # ✅ Assumes a user with ID=1 exists
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class StoryComment(models.Model):
    story = models.ForeignKey(Story, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        default=1  # ✅ Default user for existing comments
    )
    comment = models.TextField(default='No comment yet')  # ✅ Default comment text
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Comment by {self.user.username} on {self.story.title}"


class StoryRating(models.Model):
    story = models.ForeignKey(Story, on_delete=models.CASCADE, related_name='ratings')
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        default=1  # ✅ Default user for existing ratings
    )
    rating = models.IntegerField(default=5)  # ✅ Default rating 5 stars for existing rows
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.rating} by {self.user.username} for {self.story.title}"
