from decimal import Decimal

from payments.services import PaymentError, refund_card


def test_refund_increases_balance(card):
    refund_card(card, Decimal("250.00"))
    card.refresh_from_db()
    assert card.balance == Decimal("1250.00")


def test_refund_zero_amount_fails(card):
    failed = False
    try:
        refund_card(card, Decimal("0"))
    except PaymentError:
        failed = True
    assert failed
    card.refresh_from_db()
    assert card.balance == Decimal("1000.00")
