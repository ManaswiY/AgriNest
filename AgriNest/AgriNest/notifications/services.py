# notifications/services.py
from django.contrib.auth import get_user_model
from django.urls import reverse
from .models import Notification, NotificationType

User = get_user_model()

class NotificationService:
    """Service class to create and send notifications"""
    
    @staticmethod
    def create_notification(recipient, title, message, notification_type=NotificationType.SYSTEM, 
                          link=None, order_id=None, product_id=None):
        """Create a new notification"""
        notification = Notification.objects.create(
            recipient=recipient,
            title=title,
            message=message,
            notification_type=notification_type,
            link=link,
            order_id=order_id,
            product_id=product_id
        )
        return notification
    
    @classmethod
    def notify_order_confirmed(cls, user, order_id):
        """Notify user when order is confirmed"""
        return cls.create_notification(
            recipient=user,
            title="Order Confirmed",
            message=f"Your order #{order_id} has been confirmed and is being prepared for delivery.",
            notification_type=NotificationType.ORDER,
            link=reverse('orders:detail', args=[order_id]),
            order_id=order_id
        )
    
    @classmethod
    def notify_order_shipped(cls, user, order_id):
        """Notify user when order is shipped"""
        return cls.create_notification(
            recipient=user,
            title="Order Shipped",
            message=f"Your order #{order_id} is out for delivery and will arrive soon.",
            notification_type=NotificationType.ORDER,
            link=reverse('orders:detail', args=[order_id]),
            order_id=order_id
        )
    
    @classmethod
    def notify_product_back_in_stock(cls, user, product_name, product_id):
        """Notify user when product is back in stock"""
        return cls.create_notification(
            recipient=user,
            title="Product Back in Stock",
            message=f"{product_name} is now back in stock!",
            notification_type=NotificationType.PRODUCT,
            link=reverse('products:product_detail', args=[product_id]),
            product_id=product_id
        )
    
    @classmethod
    def notify_support_response(cls, user, ticket_id):
        """Notify user of support ticket response"""
        return cls.create_notification(
            recipient=user,
            title="Support Response",
            message="You have received a response to your support ticket.",
            notification_type=NotificationType.SUPPORT,
            link=reverse('support:detail', args=[ticket_id])
        )
    
    @classmethod
    def notify_promotion(cls, user, promotion_message):
        """Send promotional notification"""
        return cls.create_notification(
            recipient=user,
            title="Special Promotion",
            message=promotion_message,
            notification_type=NotificationType.PROMOTION
        )
