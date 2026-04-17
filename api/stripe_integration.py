import stripe
from stripe import StripeClient
from typing import Optional


class StripeManager:
    def __init__(self, api_key: str):
        self.client = StripeClient(api_key)

    def create_checkout_session(
        self,
        price_id: str,
        customer_email: str,
        success_url: str,
        cancel_url: str,
        metadata: dict = None
    ) -> dict:
        session = stripe.checkout.Session.create(
            client_reference_id=customer_email,
            mode="subscription",
            payment_method_types=["card"],
            line_items=[{"price": price_id, "quantity": 1}],
            customer_email=customer_email,
            success_url=success_url,
            cancel_url=cancel_url,
            metadata=metadata or {}
        )
        return {
            "session_id": session.id,
            "url": session.url
        }

    def create_customer(self, email: str, name: str = None) -> dict:
        customer = stripe.Customer.create(
            email=email,
            name=name
        )
        return {
            "customer_id": customer.id,
            "email": customer.email
        }

    def get_subscription(self, subscription_id: str) -> dict:
        sub = stripe.Subscription.retrieve(subscription_id)
        return {
            "id": sub.id,
            "status": sub.status,
            "current_period_end": sub.current_period_end,
            "customer": sub.customer
        }

    def cancel_subscription(self, subscription_id: str) -> bool:
        try:
            stripe.Subscription.delete(subscription_id)
            return True
        except stripe.StripeError:
            return False

    def handle_webhook(self, payload: bytes, signature: str, webhook_secret: str) -> dict:
        event = stripe.Webhook.construct_event(
            payload, signature, webhook_secret
        )
        return {
            "type": event.type,
            "data": event.data.object
        }

    def create_product(self, name: str, price: int, currency: str = "usd") -> dict:
        product = stripe.Product.create(name=name)
        price_obj = stripe.Price.create(
            product=product.id,
            unit_amount=price,
            currency=currency,
            recurring={"interval": "month"}
        )
        return {
            "product_id": product.id,
            "price_id": price_obj.id
        }

    def get_customer(self, customer_id: str) -> dict:
        customer = stripe.Customer.retrieve(customer_id)
        return {
            "id": customer.id,
            "email": customer.email,
            "name": customer.name
        }