from enum import Enum
from pydantic import BaseModel
from datetime import datetime, timezone
from typing import Optional, Dict
import random
import asyncio
import uuid


class PaymentStatus(Enum):
    SUCCESS = "Success"
    FAILED = "Failed"
    PENDING = "Pending"


class PaymentMethod(Enum):
    UPI = "upi"
    CARD = "card"
    NETBANKING = "netbanking"
    WALLET = "wallet"


class PaymentRequest(BaseModel):
    amount: float
    currency: str = "INR"
    payment_method: PaymentMethod
    customer_id: str
    description: str
    callback_url: Optional[str] = None


class PaymentResult(BaseModel):
    status: PaymentStatus
    transaction_id: str
    gateway_transaction_id: str
    amount: float
    fee: float
    gateway_name: str
    response_code: str
    response_message: str
    processed_at: datetime
    metadata: Optional[Dict] = None


class BasePaymentProvider:
    def __init__(self, name: str, success_rate: float, fee_percentage: float):
        self.name = name
        self.success_rate = success_rate
        self.fee_percentage = fee_percentage
        self.daily_processed = 0
        self.daily_limit = 100000

    async def process_payment(self, request: PaymentRequest):
        await asyncio.sleep(random.uniform(1, 3))

        if (
            self.daily_processed >= self.daily_limit
        ):  # checks for daily transaction limit
            return self._failure_result(
                request, "DAILY_LIMIT_EXCEEDED", "Daily processing limit reached"
            )

        failures = self._failure_scenarios(
            request
        )  # Checks for any failures occured in the request

        if (
            failures
        ):  # If failures occure, Return them using the PaymentResult model through this below method
            return self._failure_result(request, failures["code"], failures["message"])

        self.daily_processed += request.amount
        return self._success_result(request)

    async def _failure_scenarios(self, request: PaymentRequest):
        if (
            random.random() > self.success_rate
        ):  # This will return random error as if it is a real bank, Here the randomness will be quiet low because of higher successrate for most payment gateways
            if request.payment_method == PaymentMethod.CARD:
                typical_failures = [
                    {
                        "code": "CARD_DECLINED",
                        "message": "Card declined by issuing bank,random Mock issue that from Bank",
                    }
                ]
            elif request.payment_method == PaymentMethod.UPI:
                typical_failures = [
                    {
                        "code": "UPI_DECLINED",
                        "message": "Transaction declined by UPI,random Mock issue that from Bank",
                    }
                ]
            elif request.payment_method == PaymentMethod.NETBANKING:
                failures = [
                    {
                        "code": "BANK_DECLINED",
                        "message": "Transaction declined by bank,,random Mock issue that from Bank",
                    },
                ]
            else:  # WALLET
                failures = [
                    {
                        "code": "WALLET_INSUFFICIENT",
                        "message": "Insufficient wallet balance,random Mock issue that from Bank",
                    },
                ]

            return random.choice(failures)
        if (
            request.amount > 50000 and random.random() < 0.1
        ):  # 10% additional failure for high amounts
            return {
                "code": "RISK_CHECK_FAILED",
                "message": "Transaction flagged by risk system",
            }

        return None

    async def _success_result(self, request: PaymentRequest):
        transaction_id = str(uuid.uuid4())
        gateway_id = f"{self.name.lower()}_{uuid.uuid4().hex[:12]}"
        fee = request.amount * self.fee_percentage

        return PaymentResult(
            status=PaymentStatus.SUCCESS,
            transaction_id=transaction_id,
            gateway_transaction_id=gateway_id,
            gateway_name=self.name,
            amount=request.amount,
            fee=fee,
            response_code="SUCCESS",
            processed_at=datetime,
            metadata={
                "payment_method": request.payment_method.value,
                "customer_id": request.customer_id,
                "gateway_fee": fee,
                "net_amount": request.amount - fee,
            },
        )

    async def _failure_result(self, request, code, message):
        transaction_id = str(uuid.uuid4())
        return PaymentResult(
            status=PaymentStatus.FAILED,
            transaction_id=transaction_id,
            gateway_name=self.name,
            gateway_transaction_id="",
            amount=request.amount,
            fee=0.0,
            gateway_name=self.name,
            response_code=code,
            response_message=message,
            processed_at=datetime.now(timezone.utc),
            metadata={
                "payment_method": request.payment_method.value,
                "customer_id": request.customer_id,
                "failure_reason": message,
            },
        )


class MockRazorPay(BasePaymentProvider):
    def __init__(self, name, success_rate, fee_percentage):
        super().__init__(name="Razor", success_rate=0.95, fee_percentage=0.020)
        self.supported_methods = [
            PaymentMethod.CARD,
            PaymentMethod.UPI,
            PaymentMethod.NETBANKING,
            PaymentMethod.WALLET,
        ]
        self.min_amount = 1.00
        self.max_amount = 1000000.00

    def process_payment(self, request):
        if request.payment_method not in self.supported_methods:
            return self._create_failed_result(
                request,
                "UNSUPPORTED_METHOD",
                f"{request.payment_method.value} not supported by Razorpay",
            )
        if request.amount > self.max_amount or request.amount < self.min_amount:
            return self._create_failed_result(
                request,
                "AMOUNT_LIMIT",
                f"Transactions lower than {self.max_amount} and higher than {self.max_amount} are not supported by Razorpay",
            )
        if request.payment_method == PaymentMethod.UPI:
            self.success_rate = 0.97
        return super().process_payment(request)

class MockPaypal(BasePaymentProvider):
    def __init__(self, name, success_rate, fee_percentage):
        super().__init__(name="PayPal", success_rate=0.92, fee_percentage=0.018)
        self.supported_methods = [PaymentMethod.CARD, PaymentMethod.NETBANKING, PaymentMethod.WALLET]
        self.min_amount = 1.00
        self.max_amount = 500000.00

    def process_payment(self, request):
        if request.payment_method not in self.supported_methods:
            return self._create_failed_result(
                request,
                "UNSUPPORTED_METHOD",
                f"{request.payment_method.value} not supported by PayPal",
            )
        if request.amount > self.max_amount or request.amount < self.min_amount:
            return self._create_failed_result(
                request,
                "AMOUNT_LIMIT",
                f"Transactions lower than {self.max_amount} and higher than {self.max_amount} are not supported by PayPal",
            )
        if request.payment_method == PaymentMethod.CARD:
            self.success_rate = 0.92
        return super().process_payment(request)
    
