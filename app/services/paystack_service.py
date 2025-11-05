"""Paystack payment service"""

import requests
from app.config import settings
from app.core.exceptions import PaymentException
from typing import Dict


class PaystackService:
    """Service for Paystack payment integration"""

    BASE_URL = settings.PAYSTACK_BASE_URL
    SECRET_KEY = settings.PAYSTACK_SECRET_KEY

    @staticmethod
    def _get_headers() -> Dict[str, str]:
        """Get authorization headers"""
        return {
            "Authorization": f"Bearer {PaystackService.SECRET_KEY}",
            "Content-Type": "application/json"
        }

    @staticmethod
    def initialize_transaction(
        email: str,
        amount: int,  # Amount in kobo (multiply by 100)
        reference: str,
        callback_url: str = None
    ) -> Dict:
        """
        Initialize Paystack transaction

        Args:
            email: Customer email
            amount: Amount in kobo (e.g., 2900000 for ₦29,000)
            reference: Unique transaction reference
            callback_url: Optional callback URL

        Returns:
            Transaction data including authorization_url

        Raises:
            PaymentException: If initialization fails
        """
        try:
            url = f"{PaystackService.BASE_URL}/transaction/initialize"

            payload = {
                "email": email,
                "amount": amount,
                "reference": reference,
                "currency": "NGN"  # Naira
            }

            if callback_url:
                payload["callback_url"] = callback_url

            response = requests.post(
                url,
                json=payload,
                headers=PaystackService._get_headers()
            )

            data = response.json()

            if not data.get("status"):
                raise PaymentException(
                    message=data.get("message", "Payment initialization failed")
                )

            return data["data"]

        except requests.RequestException as e:
            raise PaymentException(message=f"Payment gateway error: {str(e)}")

    @staticmethod
    def verify_transaction(reference: str) -> Dict:
        """
        Verify Paystack transaction

        Args:
            reference: Transaction reference

        Returns:
            Transaction data

        Raises:
            PaymentException: If verification fails
        """
        try:
            url = f"{PaystackService.BASE_URL}/transaction/verify/{reference}"

            response = requests.get(
                url,
                headers=PaystackService._get_headers()
            )

            data = response.json()

            if not data.get("status"):
                raise PaymentException(
                    message=data.get("message", "Payment verification failed")
                )

            return data["data"]

        except requests.RequestException as e:
            raise PaymentException(message=f"Payment verification error: {str(e)}")

    @staticmethod
    def create_customer(email: str, first_name: str, last_name: str) -> Dict:
        """
        Create Paystack customer

        Args:
            email: Customer email
            first_name: First name
            last_name: Last name

        Returns:
            Customer data including customer_code

        Raises:
            PaymentException: If creation fails
        """
        try:
            url = f"{PaystackService.BASE_URL}/customer"

            payload = {
                "email": email,
                "first_name": first_name,
                "last_name": last_name
            }

            response = requests.post(
                url,
                json=payload,
                headers=PaystackService._get_headers()
            )

            data = response.json()

            if not data.get("status"):
                raise PaymentException(
                    message=data.get("message", "Customer creation failed")
                )

            return data["data"]

        except requests.RequestException as e:
            raise PaymentException(message=f"Customer creation error: {str(e)}")

    @staticmethod
    def verify_webhook_signature(payload: str, signature: str) -> bool:
        """
        Verify Paystack webhook signature

        Args:
            payload: Raw request body
            signature: X-Paystack-Signature header

        Returns:
            True if signature is valid
        """
        import hmac
        import hashlib

        expected_signature = hmac.new(
            settings.PAYSTACK_WEBHOOK_SECRET.encode('utf-8'),
            payload.encode('utf-8'),
            hashlib.sha512
        ).hexdigest()

        return hmac.compare_digest(expected_signature, signature)
