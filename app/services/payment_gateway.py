"""
Razorpay Payment Gateway Integration
Handles UPI payment creation, verification, and webhooks
"""

import razorpay
from flask import current_app
import hmac
import hashlib
import logging

logger = logging.getLogger(__name__)


class PaymentGateway:
    """Razorpay payment gateway integration for UPI payments"""
    
    def __init__(self):
        """Initialize Razorpay client with API credentials"""
        try:
            self.client = razorpay.Client(
                auth=(
                    current_app.config.get('RAZORPAY_KEY_ID', ''),
                    current_app.config.get('RAZORPAY_KEY_SECRET', '')
                )
            )
            self.client.set_app_details({
                "title": "HostelOS",
                "version": "1.0.0"
            })
        except Exception as e:
            logger.error(f"Failed to initialize Razorpay client: {e}")
            self.client = None
    
    def create_payment_link(self, invoice, amount_paise, student_email=None, student_phone=None):
        """
        Create Razorpay payment link with UPI support
        
        Args:
            invoice: Invoice model instance
            amount_paise: Amount in paise (smallest currency unit)
            student_email: Student email (optional)
            student_phone: Student phone (optional)
        
        Returns:
            dict: Payment link details or error
        """
        if not self.client:
            return {
                'success': False,
                'error': 'Payment gateway not configured'
            }
        
        try:
            # Prepare customer details
            customer_data = {
                "name": invoice.student.user.full_name,
            }
            
            if student_email:
                customer_data["email"] = student_email
            if student_phone:
                customer_data["contact"] = student_phone
            
            # Create payment link
            payment_link = self.client.payment_link.create({
                "amount": amount_paise,
                "currency": "INR",
                "description": f"Payment for Invoice {invoice.invoice_number}",
                "customer": customer_data,
                "notify": {
                    "sms": bool(student_phone),
                    "email": bool(student_email)
                },
                "reminder_enable": True,
                "notes": {
                    "invoice_id": str(invoice.id),
                    "invoice_number": invoice.invoice_number,
                    "student_id": str(invoice.student_id)
                },
                "callback_url": f"{current_app.config.get('BASE_URL', '')}/students/payment-callback/{invoice.id}",
                "callback_method": "get",
                "upi_link": True  # Enable UPI deep linking
            })
            
            logger.info(f"Payment link created: {payment_link['id']} for invoice {invoice.id}")
            
            return {
                'success': True,
                'payment_link_id': payment_link['id'],
                'short_url': payment_link['short_url'],
                'reference_id': payment_link.get('reference_id'),
                'status': payment_link.get('status')
            }
            
        except Exception as e:
            logger.error(f"Payment link creation failed: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def verify_webhook_signature(self, payload, signature):
        """
        Verify Razorpay webhook signature for security
        
        Args:
            payload: Raw webhook payload (string)
            signature: X-Razorpay-Signature header value
        
        Returns:
            bool: True if signature is valid
        """
        webhook_secret = current_app.config.get('RAZORPAY_WEBHOOK_SECRET', '')
        
        if not webhook_secret:
            logger.warning("Webhook secret not configured")
            return False
        
        try:
            expected_signature = hmac.new(
                webhook_secret.encode('utf-8'),
                payload.encode('utf-8'),
                hashlib.sha256
            ).hexdigest()
            
            return hmac.compare_digest(expected_signature, signature)
        except Exception as e:
            logger.error(f"Webhook signature verification failed: {e}")
            return False
    
    def verify_payment_signature(self, razorpay_order_id, razorpay_payment_id, razorpay_signature):
        """
        Verify payment signature from Razorpay
        
        Args:
            razorpay_order_id: Order ID
            razorpay_payment_id: Payment ID
            razorpay_signature: Signature to verify
        
        Returns:
            bool: True if signature is valid
        """
        if not self.client:
            return False
        
        try:
            self.client.utility.verify_payment_signature({
                'razorpay_order_id': razorpay_order_id,
                'razorpay_payment_id': razorpay_payment_id,
                'razorpay_signature': razorpay_signature
            })
            return True
        except Exception as e:
            logger.error(f"Payment signature verification failed: {e}")
            return False
    
    def get_payment_details(self, payment_id):
        """
        Fetch payment details from Razorpay
        
        Args:
            payment_id: Razorpay payment ID
        
        Returns:
            dict: Payment details or error
        """
        if not self.client:
            return {
                'success': False,
                'error': 'Payment gateway not configured'
            }
        
        try:
            payment = self.client.payment.fetch(payment_id)
            
            return {
                'success': True,
                'payment': payment
            }
        except Exception as e:
            logger.error(f"Failed to fetch payment details: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_payment_link_details(self, payment_link_id):
        """
        Fetch payment link details from Razorpay
        
        Args:
            payment_link_id: Razorpay payment link ID
        
        Returns:
            dict: Payment link details or error
        """
        if not self.client:
            return {
                'success': False,
                'error': 'Payment gateway not configured'
            }
        
        try:
            payment_link = self.client.payment_link.fetch(payment_link_id)
            
            return {
                'success': True,
                'payment_link': payment_link
            }
        except Exception as e:
            logger.error(f"Failed to fetch payment link details: {e}")
            return {
                'success': False,
                'error': str(e)
            }


def get_payment_gateway():
    """
    Factory function to get PaymentGateway instance
    
    Returns:
        PaymentGateway: Configured payment gateway instance
    """
    return PaymentGateway()
