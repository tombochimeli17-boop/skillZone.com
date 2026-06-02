from django.core.mail import send_mail, EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings
from django.utils import timezone

def send_admin_notification(subject, template, context):
    """Send email notification to admin"""
    try:
        html_message = render_to_string(f'Main/emails/{template}', context)
        plain_message = f"""
        Subject: {subject}
        
        {context.get('message', 'No message provided')}
        
        ---
        Sent from SkillZone Platform
        """
        
        send_mail(
            subject=subject,
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.ADMIN_EMAIL],
            html_message=html_message,
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"Email error: {e}")
        return False


def send_ticket_notification(ticket):
    """Send notification when someone creates a support ticket"""
    subject = f"New Support Ticket: {ticket.get_ticket_type_display()} - {ticket.subject}"
    context = {
        'ticket': ticket,
        'admin_url': getattr(settings, 'SITE_URL', 'http://127.0.0.1:8000'),
        'message': f"""
        New support ticket received!
        
        Type: {ticket.get_ticket_type_display()}
        From: {ticket.name} ({ticket.email})
        Subject: {ticket.subject}
        Message: {ticket.message}
        
        View in admin panel to respond.
        """
    }
    return send_admin_notification(subject, 'support_ticket.html', context)


def send_tutor_application_notification(tutor_profile):
    """Send notification when someone applies to become a tutor"""
    subject = f"New Tutor Application: {tutor_profile.user.username}"
    context = {
        'tutor': tutor_profile,
        'admin_url': getattr(settings, 'SITE_URL', 'http://127.0.0.1:8000'),
        'message': f"""
        New tutor application received!
        
        Name: {tutor_profile.user.fullname or tutor_profile.user.username}
        Email: {tutor_profile.user.email}
        Course: {tutor_profile.skill.title}
        WhatsApp: {tutor_profile.whatsapp_number}
        Bio: {tutor_profile.bio}
        
        Please review and approve in admin panel.
        """
    }
    return send_admin_notification(subject, 'tutor_application.html', context)


def send_report_notification(ticket):
    """Send notification when someone reports an issue"""
    subject = f"New Report: {ticket.get_ticket_type_display()} - {ticket.subject}"
    context = {
        'ticket': ticket,
        'admin_url': getattr(settings, 'SITE_URL', 'http://127.0.0.1:8000'),
        'message': f"""
        New issue report received!
        
        Type: {ticket.get_ticket_type_display()}
        From: {ticket.name} ({ticket.email})
        Subject: {ticket.subject}
        Message: {ticket.message}
        
        View in admin panel to respond.
        """
    }
    return send_admin_notification(subject, 'support_ticket.html', context)


def send_newsletter_subscription_notification(email):
    """Send notification when someone subscribes to newsletter"""
    subject = f"New Newsletter Subscription: {email}"
    context = {
        'email': email,
        'admin_url': getattr(settings, 'SITE_URL', 'http://127.0.0.1:8000'),
        'message': f"""
        New newsletter subscriber!
        
        Email: {email}
        Date: {timezone.now().strftime('%Y-%m-%d %H:%M:%S')}
        
        Total subscribers count has increased.
        """
    }
    return send_admin_notification(subject, 'newsletter_subscription.html', context)


def send_welcome_email(subscriber_email):
    """Send welcome email to new subscriber"""
    try:
        subject = "Welcome to SkillZone Newsletter!"
        site_url = getattr(settings, 'SITE_URL', 'http://127.0.0.1:8000')
        
        html_message = render_to_string('Main/emails/welcome_newsletter.html', {
            'email': subscriber_email,
            'site_url': site_url
        })
        
        send_mail(
            subject=subject,
            message=f"Welcome to SkillZone! You've been subscribed to our newsletter.",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[subscriber_email],
            html_message=html_message,
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"Welcome email error: {e}")
        return False


def send_confirmation_email(email):
    """Alias for send_welcome_email - for compatibility"""
    return send_welcome_email(email)


def send_bulk_newsletter(subject, message, subscribers):
    """Send newsletter to all subscribers"""
    success_count = 0
    fail_count = 0
    site_url = getattr(settings, 'SITE_URL', 'http://127.0.0.1:8000')
    
    for subscriber in subscribers:
        try:
            html_message = render_to_string('Main/emails/newsletter.html', {
                'subject': subject,
                'message': message,
                'email': subscriber.email,
                'site_url': site_url
            })
            
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[subscriber.email],
                html_message=html_message,
                fail_silently=False,
            )
            success_count += 1
        except Exception as e:
            fail_count += 1
            print(f"Failed to send to {subscriber.email}: {e}")
    
    return success_count, fail_count