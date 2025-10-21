from datetime import datetime
from decimal import Decimal
from typing import Dict, List, Optional, Union
from dataclasses import dataclass
import uuid
import json
import logging
from pathlib import Path

@dataclass
class PaymentMethod:
    """Data class for payment methods."""
    id: str
    name: str
    type: str  # cash, card, digital
    enabled: bool = True
    details: Dict = None

@dataclass
class Transaction:
    """Data class for financial transactions."""
    id: str
    timestamp: datetime
    amount: Decimal
    type: str  # payment, refund, adjustment
    payment_method: str
    status: str  # pending, completed, failed, refunded
    session_id: Optional[str] = None
    user_id: Optional[int] = None
    description: str = ""
    reference: str = ""

@dataclass
class Invoice:
    """Data class for invoices."""
    id: str
    user_id: int
    created_date: datetime
    due_date: datetime
    items: List[Dict]
    subtotal: Decimal
    tax: Decimal
    total: Decimal
    status: str  # draft, sent, paid, overdue, cancelled
    paid_amount: Decimal = Decimal('0')
    notes: str = ""

class BillingManager:
    """Manages billing, payments, and financial transactions."""
    
    def __init__(self, data_dir: str = "data/billing"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        self.transactions: Dict[str, Transaction] = {}
        self.invoices: Dict[str, Invoice] = {}
        self.payment_methods: Dict[str, PaymentMethod] = {}
        
        self.logger = logging.getLogger(__name__)
        self.load_data()
        self.setup_default_payment_methods()

    def setup_default_payment_methods(self) -> None:
        """Set up default payment methods."""
        defaults = [
            ("cash", "Cash", "cash", {}),
            ("card", "Credit/Debit Card", "card", {
                "supported_types": ["visa", "mastercard", "amex"]
            }),
            ("digital", "Digital Payment", "digital", {
                "providers": ["paypal", "venmo"]
            })
        ]
        
        for method_id, name, type_, details in defaults:
            if method_id not in self.payment_methods:
                self.add_payment_method(name, type_, details)

    def add_payment_method(self, name: str, type_: str,
                         details: Dict = None) -> PaymentMethod:
        """Add a new payment method."""
        method = PaymentMethod(
            id=str(uuid.uuid4()),
            name=name,
            type=type_,
            details=details or {}
        )
        self.payment_methods[method.id] = method
        self.save_data()
        return method

    def process_payment(self, amount: Union[Decimal, float], payment_method: str,
                       user_id: Optional[int] = None,
                       session_id: Optional[str] = None,
                       description: str = "") -> Transaction:
        """Process a payment transaction."""
        try:
            if payment_method not in self.payment_methods:
                raise ValueError(f"Invalid payment method: {payment_method}")
            
            if not self.payment_methods[payment_method].enabled:
                raise ValueError(f"Payment method {payment_method} is disabled")
            
            amount = Decimal(str(amount))
            if amount <= 0:
                raise ValueError("Payment amount must be positive")
            
            transaction = Transaction(
                id=str(uuid.uuid4()),
                timestamp=datetime.now(),
                amount=amount,
                type="payment",
                payment_method=payment_method,
                status="completed",
                user_id=user_id,
                session_id=session_id,
                description=description
            )
            
            self.transactions[transaction.id] = transaction
            self.save_data()
            
            self.logger.info(
                f"Processed payment: ${amount} via {payment_method}"
            )
            return transaction
            
        except Exception as e:
            self.logger.error(f"Error processing payment: {e}")
            raise

    def create_invoice(self, user_id: int, items: List[Dict],
                      due_days: int = 30) -> Invoice:
        """Create a new invoice."""
        try:
            # Calculate totals
            subtotal = sum(Decimal(str(item['amount'])) for item in items)
            tax = subtotal * Decimal('0.1')  # 10% tax rate
            total = subtotal + tax
            
            invoice = Invoice(
                id=str(uuid.uuid4()),
                user_id=user_id,
                created_date=datetime.now(),
                due_date=datetime.now() + timedelta(days=due_days),
                items=items,
                subtotal=subtotal,
                tax=tax,
                total=total,
                status="draft"
            )
            
            self.invoices[invoice.id] = invoice
            self.save_data()
            return invoice
            
        except Exception as e:
            self.logger.error(f"Error creating invoice: {e}")
            raise

    def process_refund(self, transaction_id: str,
                      amount: Optional[Union[Decimal, float]] = None,
                      reason: str = "") -> Transaction:
        """Process a refund for a transaction."""
        try:
            if transaction_id not in self.transactions:
                raise ValueError(f"Transaction {transaction_id} not found")
            
            original = self.transactions[transaction_id]
            if original.status == "refunded":
                raise ValueError("Transaction already refunded")
            
            refund_amount = Decimal(str(amount)) if amount else original.amount
            if refund_amount > original.amount:
                raise ValueError("Refund amount cannot exceed original amount")
            
            # Create refund transaction
            refund = Transaction(
                id=str(uuid.uuid4()),
                timestamp=datetime.now(),
                amount=refund_amount,
                type="refund",
                payment_method=original.payment_method,
                status="completed",
                user_id=original.user_id,
                session_id=original.session_id,
                description=f"Refund for transaction {transaction_id}: {reason}",
                reference=transaction_id
            )
            
            # Update original transaction
            original.status = "refunded"
            
            self.transactions[refund.id] = refund
            self.save_data()
            
            self.logger.info(
                f"Processed refund: ${refund_amount} for "
                f"transaction {transaction_id}"
            )
            return refund
            
        except Exception as e:
            self.logger.error(f"Error processing refund: {e}")
            raise

    def get_user_transactions(self, user_id: int) -> List[Transaction]:
        """Get all transactions for a user."""
        return [t for t in self.transactions.values() if t.user_id == user_id]

    def get_user_invoices(self, user_id: int) -> List[Invoice]:
        """Get all invoices for a user."""
        return [i for i in self.invoices.values() if i.user_id == user_id]

    def get_transaction_history(self, start_date: datetime,
                              end_date: datetime) -> List[Transaction]:
        """Get transaction history for a date range."""
        return [t for t in self.transactions.values()
                if start_date <= t.timestamp <= end_date]

    def get_revenue_report(self, start_date: datetime,
                          end_date: datetime) -> Dict:
        """Generate revenue report for a date range."""
        transactions = self.get_transaction_history(start_date, end_date)
        
        total_revenue = sum(t.amount for t in transactions 
                          if t.type == "payment" and t.status == "completed")
        total_refunds = sum(t.amount for t in transactions 
                          if t.type == "refund" and t.status == "completed")
        
        payment_methods = {}
        for t in transactions:
            if t.type == "payment" and t.status == "completed":
                method = t.payment_method
                payment_methods[method] = (
                    payment_methods.get(method, Decimal('0')) + t.amount
                )
        
        return {
            "start_date": start_date,
            "end_date": end_date,
            "total_revenue": total_revenue,
            "total_refunds": total_refunds,
            "net_revenue": total_revenue - total_refunds,
            "payment_methods": payment_methods,
            "transaction_count": len(transactions)
        }

    def save_data(self) -> None:
        """Save billing data to files."""
        try:
            # Save transactions
            transactions_data = {
                id_: self._serialize_transaction(t)
                for id_, t in self.transactions.items()
            }
            with open(self.data_dir / "transactions.json", "w") as f:
                json.dump(transactions_data, f, indent=2)
            
            # Save invoices
            invoices_data = {
                id_: self._serialize_invoice(i)
                for id_, i in self.invoices.items()
            }
            with open(self.data_dir / "invoices.json", "w") as f:
                json.dump(invoices_data, f, indent=2)
            
            # Save payment methods
            payment_methods_data = {
                id_: self._serialize_payment_method(m)
                for id_, m in self.payment_methods.items()
            }
            with open(self.data_dir / "payment_methods.json", "w") as f:
                json.dump(payment_methods_data, f, indent=2)
                
        except Exception as e:
            self.logger.error(f"Error saving billing data: {e}")
            raise

    def load_data(self) -> None:
        """Load billing data from files."""
        try:
            # Load transactions
            if (self.data_dir / "transactions.json").exists():
                with open(self.data_dir / "transactions.json", "r") as f:
                    data = json.load(f)
                    self.transactions = {
                        id_: self._deserialize_transaction(t)
                        for id_, t in data.items()
                    }
            
            # Load invoices
            if (self.data_dir / "invoices.json").exists():
                with open(self.data_dir / "invoices.json", "r") as f:
                    data = json.load(f)
                    self.invoices = {
                        id_: self._deserialize_invoice(i)
                        for id_, i in data.items()
                    }
            
            # Load payment methods
            if (self.data_dir / "payment_methods.json").exists():
                with open(self.data_dir / "payment_methods.json", "r") as f:
                    data = json.load(f)
                    self.payment_methods = {
                        id_: self._deserialize_payment_method(m)
                        for id_, m in data.items()
                    }
                    
        except Exception as e:
            self.logger.error(f"Error loading billing data: {e}")
            raise

    @staticmethod
    def _serialize_transaction(t: Transaction) -> Dict:
        """Serialize transaction to dictionary."""
        return {
            "id": t.id,
            "timestamp": t.timestamp.isoformat(),
            "amount": str(t.amount),
            "type": t.type,
            "payment_method": t.payment_method,
            "status": t.status,
            "session_id": t.session_id,
            "user_id": t.user_id,
            "description": t.description,
            "reference": t.reference
        }

    @staticmethod
    def _deserialize_transaction(data: Dict) -> Transaction:
        """Deserialize transaction from dictionary."""
        return Transaction(
            id=data["id"],
            timestamp=datetime.fromisoformat(data["timestamp"]),
            amount=Decimal(data["amount"]),
            type=data["type"],
            payment_method=data["payment_method"],
            status=data["status"],
            session_id=data["session_id"],
            user_id=data["user_id"],
            description=data["description"],
            reference=data["reference"]
        )

    @staticmethod
    def _serialize_invoice(i: Invoice) -> Dict:
        """Serialize invoice to dictionary."""
        return {
            "id": i.id,
            "user_id": i.user_id,
            "created_date": i.created_date.isoformat(),
            "due_date": i.due_date.isoformat(),
            "items": i.items,
            "subtotal": str(i.subtotal),
            "tax": str(i.tax),
            "total": str(i.total),
            "status": i.status,
            "paid_amount": str(i.paid_amount),
            "notes": i.notes
        }

    @staticmethod
    def _deserialize_invoice(data: Dict) -> Invoice:
        """Deserialize invoice from dictionary."""
        return Invoice(
            id=data["id"],
            user_id=data["user_id"],
            created_date=datetime.fromisoformat(data["created_date"]),
            due_date=datetime.fromisoformat(data["due_date"]),
            items=data["items"],
            subtotal=Decimal(data["subtotal"]),
            tax=Decimal(data["tax"]),
            total=Decimal(data["total"]),
            status=data["status"],
            paid_amount=Decimal(data["paid_amount"]),
            notes=data["notes"]
        )

    @staticmethod
    def _serialize_payment_method(m: PaymentMethod) -> Dict:
        """Serialize payment method to dictionary."""
        return {
            "id": m.id,
            "name": m.name,
            "type": m.type,
            "enabled": m.enabled,
            "details": m.details
        }

    @staticmethod
    def _deserialize_payment_method(data: Dict) -> PaymentMethod:
        """Deserialize payment method from dictionary."""
        return PaymentMethod(
            id=data["id"],
            name=data["name"],
            type=data["type"],
            enabled=data["enabled"],
            details=data["details"]
        )

# Example usage:
if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(level=logging.INFO)
    
    # Create billing manager
    manager = BillingManager()
    
    # Process a payment
    transaction = manager.process_payment(
        amount=10.50,
        payment_method="cash",
        user_id=1,
        description="1 hour computer session"
    )
    
    # Create an invoice
    invoice = manager.create_invoice(
        user_id=1,
        items=[
            {"description": "Computer session", "amount": 10.50},
            {"description": "Printing", "amount": 2.00}
        ]
    )
    
    # Generate revenue report
    start_date = datetime.now() - timedelta(days=30)
    report = manager.get_revenue_report(start_date, datetime.now())
    print(f"Total Revenue: ${report['total_revenue']}")
