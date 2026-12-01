# notifications/management/commands/create_sample_notifications.py
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from notifications.services import NotificationService

User = get_user_model()

class Command(BaseCommand):
    help = 'Create sample notifications for testing'

    def add_arguments(self, parser):
        parser.add_argument('--user', type=str, help='Username to create notifications for')

    def handle(self, *args, **options):
        username = options.get('user')
        if username:
            try:
                user = User.objects.get(username=username)
            except User.DoesNotExist:
                self.stdout.write(
                    self.style.ERROR(f'User "{username}" not found')
                )
                return
        else:
            user = User.objects.first()
            if not user:
                self.stdout.write(
                    self.style.ERROR('No users found in database')
                )
                return

        # Create sample notifications
        notifications_created = []
        
        # Order notifications
        notifications_created.append(
            NotificationService.notify_order_confirmed(user, "ORD123")
        )
        notifications_created.append(
            NotificationService.notify_order_shipped(user, "ORD124")
        )
        
        # Product notifications
        notifications_created.append(
            NotificationService.notify_product_back_in_stock(user, "Organic Tomatoes", 1)
        )
        
        # Support notification
        notifications_created.append(
            NotificationService.notify_support_response(user, "TKT001")
        )
        
        # Promotion notification
        notifications_created.append(
            NotificationService.notify_promotion(
                user, 
                "Get 20% off on all organic products this weekend! Use code ORGANIC20"
            )
        )
        
        # System notification
        notifications_created.append(
            NotificationService.create_notification(
                recipient=user,
                title="Welcome to AgriNest!",
                message="Thank you for joining our community. Explore fresh organic products from local farmers.",
                notification_type="system"
            )
        )

        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully created {len(notifications_created)} notifications for {user.username}'
            )
        )
