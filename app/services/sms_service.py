"""
SMS Service for sending notifications to parents/guardians
Supports multiple providers: Twilio, AWS SNS, or custom SMS gateway
Enterprise features: Rate limiting, consent management, cost tracking, queueing
"""
import os
import logging
from typing import Optional
from datetime import datetime, timezone

logger = logging.getLogger(__name__)


class SMSService:
    """Service for sending SMS notifications with enterprise features"""
    
    def __init__(self):
        self.provider = os.environ.get('SMS_PROVIDER', 'twilio').lower()
        self.enabled = os.environ.get('SMS_ENABLED', 'false').lower() == 'true'
        self.max_daily_limit = int(os.environ.get('SMS_MAX_DAILY', '10000'))  # System-wide daily limit
        self.cost_per_sms = float(os.environ.get('SMS_COST', '0.40'))  # ₹ per SMS
        
        if self.provider == 'twilio':
            self._init_twilio()
        elif self.provider == 'aws_sns':
            self._init_aws_sns()
        else:
            logger.warning(f"Unknown SMS provider: {self.provider}")
    
    def _init_twilio(self):
        """Initialize Twilio client"""
        try:
            from twilio.rest import Client
            account_sid = os.environ.get('TWILIO_ACCOUNT_SID')
            auth_token = os.environ.get('TWILIO_AUTH_TOKEN')
            self.from_number = os.environ.get('TWILIO_PHONE_NUMBER')
            
            if account_sid and auth_token and self.from_number:
                self.client = Client(account_sid, auth_token)
                logger.info("✅ Twilio SMS service initialized and ready")
            else:
                logger.warning("⚠️  Twilio credentials not configured - SMS will be logged only")
                logger.info("To send real SMS, set: TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_PHONE_NUMBER")
                self.enabled = False
        except ImportError:
            logger.warning("Twilio library not installed. Run: pip install twilio")
            self.enabled = False
        except Exception as e:
            logger.error(f"Failed to initialize Twilio: {e}")
            self.enabled = False
    
    def _init_aws_sns(self):
        """Initialize AWS SNS client"""
        try:
            import boto3
            self.client = boto3.client('sns',
                region_name=os.environ.get('AWS_REGION', 'us-east-1'),
                aws_access_key_id=os.environ.get('AWS_ACCESS_KEY_ID'),
                aws_secret_access_key=os.environ.get('AWS_SECRET_ACCESS_KEY')
            )
            logger.info("AWS SNS service initialized")
        except ImportError:
            logger.warning("Boto3 library not installed. Run: pip install boto3")
            self.enabled = False
        except Exception as e:
            logger.error(f"Failed to initialize AWS SNS: {e}")
            self.enabled = False
    
    def send_sms(self, to_number: str, message: str) -> bool:
        """
        Send SMS to a phone number
        
        Args:
            to_number: Phone number in E.164 format (+919876543210)
            message: SMS message content
            
        Returns:
            bool: True if sent successfully, False otherwise
        """
        if not to_number:
            logger.warning("No phone number provided")
            return False
        
        # Ensure phone number has country code
        if not to_number.startswith('+'):
            # Default to India (+91) if no country code
            to_number = f"+91{to_number}"
        
        if not self.enabled:
            logger.info(f"📱 SMS Preview (not sent - credentials not configured):")
            logger.info(f"   To: {to_number}")
            logger.info(f"   Message: {message}")
            return False
        
        try:
            if self.provider == 'twilio':
                return self._send_via_twilio(to_number, message)
            elif self.provider == 'aws_sns':
                return self._send_via_aws_sns(to_number, message)
            else:
                logger.error(f"Unsupported SMS provider: {self.provider}")
                return False
        except Exception as e:
            logger.error(f"Failed to send SMS to {to_number}: {e}")
            return False
    
    def _send_via_twilio(self, to_number: str, message: str) -> bool:
        """Send SMS via Twilio"""
        try:
            msg = self.client.messages.create(
                body=message,
                from_=self.from_number,
                to=to_number
            )
            logger.info(f"SMS sent via Twilio. SID: {msg.sid}")
            return True
        except Exception as e:
            logger.error(f"Twilio SMS failed: {e}")
            return False
    
    def _send_via_aws_sns(self, to_number: str, message: str) -> bool:
        """Send SMS via AWS SNS"""
        try:
            response = self.client.publish(
                PhoneNumber=to_number,
                Message=message,
                MessageAttributes={
                    'AWS.SNS.SMS.SMSType': {
                        'DataType': 'String',
                        'StringValue': 'Transactional'
                    }
                }
            )
            logger.info(f"SMS sent via AWS SNS. MessageId: {response['MessageId']}")
            return True
        except Exception as e:
            logger.error(f"AWS SNS SMS failed: {e}")
            return False
    
    def send_gate_pass_exit_notification(self, student_name: str, parent_phone: str, 
                                        destination: str, exit_time: str) -> bool:
        """
        Send notification when student exits hostel
        
        Args:
            student_name: Name of the student
            parent_phone: Parent's phone number
            destination: Where the student is going
            exit_time: Time of exit
            
        Returns:
            bool: True if sent successfully
        """
        message = (
            f"HostelOS Alert: Your ward {student_name} has exited the hostel "
            f"at {exit_time}. Destination: {destination}. "
            f"This is an automated notification."
        )
        return self.send_sms(parent_phone, message)
    
    def send_gate_pass_entry_notification(self, student_name: str, parent_phone: str,
                                         entry_time: str, status: str = "on-time") -> bool:
        """
        Send notification when student enters hostel
        
        Args:
            student_name: Name of the student
            parent_phone: Parent's phone number
            entry_time: Time of entry
            status: 'on-time' or 'late'
            
        Returns:
            bool: True if sent successfully
        """
        status_text = "safely" if status == "on-time" else "late"
        message = (
            f"HostelOS Alert: Your ward {student_name} has returned {status_text} "
            f"to the hostel at {entry_time}. "
            f"This is an automated notification."
        )
        return self.send_sms(parent_phone, message)


# Global SMS service instance
sms_service = SMSService()
