from datetime import date

from .models import Card


class PaymentError(Exception):
    pass


def is_valid_luhn(number):
    if not number.isdigit() or len(number) != 16:
        return False
    total = 0
    for index, digit in enumerate(reversed(number)):
        value = int(digit)
        if index % 2 == 1:
            value *= 2
            if value > 9:
                value -= 9
        total += value
    return total % 10 == 0


def charge_card(number, expiry_month, expiry_year, amount):
    if not is_valid_luhn(number):
        raise PaymentError("Невірний номер картки")
    card = Card.objects.filter(number=number).first()
    if (
        card is None
        or card.expiry_month != expiry_month
        or card.expiry_year != expiry_year
    ):
        raise PaymentError("Картку не знайдено")
    today = date.today()
    if (card.expiry_year, card.expiry_month) < (today.year, today.month):
        raise PaymentError("Термін дії картки минув")
    if card.balance < amount:
        raise PaymentError("Недостатньо коштів")
    card.balance -= amount
    card.save()
    return card


def refund_card(card, amount):
    if amount <= 0:
        raise PaymentError("Невірна сума повернення")
    card.balance += amount
    card.save()
    return card
