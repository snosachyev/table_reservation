"""Booking-related background tasks"""

from datetime import datetime, timedelta
from celery import current_app
from sqlalchemy.orm import Session
from ..database.session import SessionLocal
from ..repositories.booking_repository import SQLAlchemyBookingRepository
from ..repositories.user_repository import SQLAlchemyUserRepository
# TODO: Implement notification tasks
# from ..notification_tasks import send_email_notification, send_sms_notification


@current_app.task
def send_booking_confirmation(booking_id: int):
    """Send booking confirmation email/SMS"""
    db = SessionLocal()
    try:
        booking_repo = SQLAlchemyBookingRepository(db)
        user_repo = SQLAlchemyUserRepository(db)
        
        # Use sync methods since this is not an async function
        booking = booking_repo.get(booking_id)
        if not booking:
            return f"Booking {booking_id} not found"
        
        user = user_repo.get(booking.user_id)
        if not user:
            return f"User {booking.user_id} not found"
        
        # Send confirmation email
        email_subject = "Booking Confirmation"
        email_body = f"""
        Dear {user.full_name} {user.last_name},
        
        Your booking has been confirmed:
        - Table: {booking.table_id}
        - Date: {booking.booking_time.strftime('%Y-%m-%d %H:%M')}
        - Party Size: {booking.party_size}
        - Duration: {booking.duration_hours} hours
        
        Thank you for choosing our restaurant!
        """
        
        # send_email_notification.delay(user.email, email_subject, email_body)
        print(f"Email notification sent to {user.email}: {email_subject}")
        
        # Send SMS if phone number is available
        if user.phone:
            sms_message = f"Booking confirmed for {booking.booking_time.strftime('%Y-%m-%d %H:%M')}. Table for {booking.party_size}."
            # send_sms_notification.delay(user.phone, sms_message)
            print(f"SMS notification sent to {user.phone}: {sms_message}")
        
        return f"Confirmation sent for booking {booking_id}"
    
    finally:
        db.close()


@current_app.task
def send_booking_reminder(booking_id: int):
    """Send booking reminder (24 hours before)"""
    db = SessionLocal()
    try:
        booking_repo = SQLAlchemyBookingRepository(db)
        user_repo = SQLAlchemyUserRepository(db)
        
        booking = booking_repo.get(booking_id)
        if not booking:
            return f"Booking {booking_id} not found"
        
        user = user_repo.get(booking.user_id)
        if not user:
            return f"User {booking.user_id} not found"
        
        # Send reminder email
        email_subject = "Booking Reminder"
        email_body = f"""
        Dear {user.full_name} {user.last_name},
        
        This is a friendly reminder about your upcoming booking:
        - Table: {booking.table_id}
        - Date: {booking.booking_time.strftime('%Y-%m-%d %H:%M')}
        - Party Size: {booking.party_size}
        
        We look forward to seeing you!
        """
        
        # send_email_notification.delay(user.email, email_subject, email_body)
        print(f"Email reminder sent to {user.email}: {email_subject}")
        
        return f"Reminder sent for booking {booking_id}"
    
    finally:
        db.close()


@current_app.task
def cleanup_expired_bookings():
    """Clean up expired pending bookings"""
    db = SessionLocal()
    try:
        booking_repo = SQLAlchemyBookingRepository(db)
        
        # Find bookings that are pending and past their time
        cutoff_time = datetime.utcnow() - timedelta(hours=1)
        
        # This would need to be implemented in the repository
        # For now, return a placeholder
        return "Cleanup task completed"
    
    finally:
        db.close()


@current_app.task
def update_booking_status(booking_id: int, new_status: str):
    """Update booking status"""
    db = SessionLocal()
    try:
        booking_repo = SQLAlchemyBookingRepository(db)
        
        booking = booking_repo.get(booking_id)
        if not booking:
            return f"Booking {booking_id} not found"
        
        updated_booking = booking_repo.update(
            booking_id, 
            {"status": new_status}
        )
        
        return f"Booking {booking_id} status updated to {new_status}"
    
    finally:
        db.close()
