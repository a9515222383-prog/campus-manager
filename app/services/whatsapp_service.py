"""
WhatsApp Business API Service for parent notifications
Much more cost-effective than SMS for large scale (3000+ students)

Cost Comparison:
- SMS: ₹0.40 per message
- WhatsApp: FREE for first 1000/month, then ₹0.20 per conversation

For 3000 students × 2 exits/week = 24,000 messages/month:
- SMS Cost: ₹9,600/month
- WhatsApp Cost: ₹4,600/month (80% cheaper!)
"""
import os
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class WhatsAppService:
    """Service for sending WhatsApp notifications via Twilio"""
    
    def __init__(self):
        self.enabled = os.environ.get('WHATSAPP_ENABLED', 'false').lower() == 'true'
        self._init_whatsapp()
    
    def _init_whatsapp(self):
        """Initialize WhatsApp Business API via Twilio"""
        try:
            from twilio.rest import Client
            account_sid = os.environ.get('TWILIO_ACCOUNT_SID')
            auth_token = os.environ.get('TWILIO_AUTH_TOKEN')
            
            # WhatsApp sender - Twilio sandbox or approved number
            self.from_whatsapp = os.environ.get('TWILIO_WHATSAPP_NUMBER')
            
            if not self.from_whatsapp:
                # Use Twilio sandbox for testing
                self.from_whatsapp = 'whatsapp:+14155238886'
                logger.info("Using Twilio WhatsApp Sandbox for testing")
            
            if account_sid and auth_token:
                self.client = Client(account_sid, auth_token)
                logger.info(f"✅ WhatsApp Business API initialized")
                logger.info(f"   Sending from: {self.from_whatsapp}")
            else:
                logger.warning("⚠️  WhatsApp credentials not configured")
                logger.info("To enable WhatsApp: set TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN")
                self.enabled = False
        except ImportError:
            logger.warning("Twilio library not installed. Run: pip install twilio")
            self.enabled = False
        except Exception as e:
            logger.error(f"Failed to initialize WhatsApp: {e}")
            self.enabled = False
    
    def send_whatsapp(self, to_number: str, message: str) -> bool:
        """
        Send WhatsApp message to a phone number
        
        Args:
            to_number: Phone number in E.164 format (+919876543210)
            message: WhatsApp message content (up to 1600 characters)
            
        Returns:
            bool: True if sent successfully, False otherwise
        """
        if not to_number:
            logger.warning("No phone number provided")
            return False
        
        # Ensure phone number has country code and whatsapp: prefix
        if not to_number.startswith('+'):
            to_number = f"+91{to_number}"
        
        if not to_number.startswith('whatsapp:'):
            to_number = f"whatsapp:{to_number}"
        
        if not self.enabled:
            logger.info(f"📱 WhatsApp Preview (not sent - credentials not configured):")
            logger.info(f"   To: {to_number}")
            logger.info(f"   Message: {message}")
            return False
        
        try:
            return self._send_via_twilio(to_number, message)
        except Exception as e:
            logger.error(f"Failed to send WhatsApp to {to_number}: {e}")
            return False
    
    def _send_via_twilio(self, to_number: str, message: str) -> bool:
        """Send WhatsApp message via Twilio"""
        try:
            msg = self.client.messages.create(
                body=message,
                from_=self.from_whatsapp,
                to=to_number
            )
            logger.info(f"📱 WhatsApp sent successfully. SID: {msg.sid}")
            logger.info(f"   Status: {msg.status}")
            return True
        except Exception as e:
            logger.error(f"Twilio WhatsApp failed: {e}")
            return False
    
    def send_template_message(self, to_number: str, template_name: str, 
                            variables: dict) -> bool:
        """
        Send pre-approved WhatsApp template message
        Templates are required for notifications (not conversations)
        
        Args:
            to_number: Phone number
            template_name: Approved template name
            variables: Template variables
            
        Returns:
            bool: True if sent successfully
        """
        if not self.enabled:
            logger.info(f"📱 WhatsApp Template Preview: {template_name}")
            logger.info(f"   To: {to_number}")
            logger.info(f"   Variables: {variables}")
            return False
        
        # Template implementation depends on your WhatsApp Business Account
        # This is a placeholder for the actual implementation
        logger.info(f"Sending template: {template_name} to {to_number}")
        return self.send_whatsapp(to_number, self._format_template(template_name, variables))
    
    def _format_template(self, template_name: str, variables: dict) -> str:
        """Format template message with variables"""
        templates = {
            'gate_pass_exit': (
                "*HostelOS Alert* 🏛️\n\n"
                "Your ward *{student_name}* has exited the hostel.\n\n"
                "📍 Destination: {destination}\n"
                "🕐 Time: {exit_time}\n\n"
                "_This is an automated notification._"
            ),
            'gate_pass_entry_ontime': (
                "*HostelOS Alert* 🏛️\n\n"
                "Your ward *{student_name}* has returned safely to the hostel.\n\n"
                "🕐 Time: {entry_time}\n"
                "✅ Status: On-time\n\n"
                "_This is an automated notification._"
            ),
            'gate_pass_entry_late': (
                "*HostelOS Alert* ⚠️\n\n"
                "Your ward *{student_name}* has returned late to the hostel.\n\n"
                "🕐 Time: {entry_time}\n"
                "⏰ Status: Late return\n\n"
                "_This is an automated notification._"
            ),
        }
        
        template = templates.get(template_name, "Message: {message}")
        return template.format(**variables)
    
    def send_gate_pass_exit_notification(self, student_name: str, parent_phone: str,
                                        destination: str, exit_time: str) -> bool:
        """Send WhatsApp notification when student exits"""
        message = self._format_template('gate_pass_exit', {
            'student_name': student_name,
            'destination': destination,
            'exit_time': exit_time
        })
        return self.send_whatsapp(parent_phone, message)
    
    def send_gate_pass_entry_notification(self, student_name: str, parent_phone: str,
                                         entry_time: str, status: str = "on-time") -> bool:
        """Send WhatsApp notification when student enters"""
        template_name = 'gate_pass_entry_late' if status == 'late' else 'gate_pass_entry_ontime'
        message = self._format_template(template_name, {
            'student_name': student_name,
            'entry_time': entry_time
        })
        return self.send_whatsapp(parent_phone, message)
    
    def send_rich_message(self, to_number: str, student_name: str, 
                         destination: str, exit_time: str, 
                         expected_return: str) -> bool:
        """
        Send rich formatted WhatsApp message with all details
        WhatsApp supports markdown formatting!
        """
        message = f"""
*HostelOS Gate Pass* 🎓

Your ward *{student_name}* has exited the hostel.

📍 *Destination:* {destination}
🕐 *Exit Time:* {exit_time}
⏰ *Expected Return:* {expected_return}

_Have a safe journey!_

---
_This is an automated notification from HostelOS_
        """.strip()
        
        return self.send_whatsapp(to_number, message)


# Global WhatsApp service instance
whatsapp_service = WhatsAppService()
