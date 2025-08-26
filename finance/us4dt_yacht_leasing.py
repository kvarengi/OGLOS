#!/usr/bin/env python3
"""
US4DT Yacht Leasing - Hospi Escrow
Лизинг яхты для мероприятий в US4DT с эскроу-посредником Хоспи (Hospi)
"""

import os
import json
import time
from datetime import datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, List, Any

CURRENCY = 'US4DT'

class Money:
    @staticmethod
    def q(val: Decimal) -> Decimal:
        return val.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

    @staticmethod
    def s(val: Decimal) -> str:
        return str(Money.q(val))

class HospiEscrow:
    """Эскроу-посредник Хоспи"""
    def __init__(self):
        self.account = 'ESCROW:HOSPI'
        self.holds: Dict[str, Decimal] = {}
        self.released: Dict[str, Decimal] = {}

    def hold(self, lease_id: str, amount: Decimal):
        self.holds[lease_id] = self.holds.get(lease_id, Decimal('0')) + amount

    def release(self, lease_id: str, to_beneficiary: str, amount: Decimal) -> Dict[str, Any]:
        self.holds[lease_id] = self.holds.get(lease_id, Decimal('0')) - amount
        self.released[lease_id] = self.released.get(lease_id, Decimal('0')) + amount
        return {
            'escrow': self.account,
            'lease_id': lease_id,
            'beneficiary': to_beneficiary,
            'released': Money.s(amount),
            'timestamp': datetime.now().isoformat()
        }

class YachtLeasing:
    """Лизинг яхты для мероприятий"""
    def __init__(self):
        self.lessor = 'US4DT:BANSHEE_LEASING'
        self.hospi = HospiEscrow()

    def create_contract(self,
                        yacht_name: str,
                        total_price: Decimal,
                        advance_percent: Decimal,
                        term_months: int,
                        rate_annual: Decimal,
                        service_fee_monthly: Decimal,
                        events_per_month: int = 2) -> Dict[str, Any]:
        lease_id = f'YL-{int(time.time())}'
        start_date = datetime.now()
        end_date = start_date + timedelta(days=30*term_months)

        advance = Money.q(total_price * advance_percent)
        principal = Money.q(total_price - advance)
        monthly_rate = rate_annual / Decimal('12')

        # Аннуитетный платеж по телу + проценты (приближённо)
        if monthly_rate > 0:
            annuity = Money.q(principal * (monthly_rate * (1 + monthly_rate) ** term_months) / (((1 + monthly_rate) ** term_months) - 1))
        else:
            annuity = Money.q(principal / term_months)

        schedule: List[Dict[str, Any]] = []
        balance = principal
        current = start_date
        for i in range(1, term_months + 1):
            interest = Money.q(balance * monthly_rate)
            principal_part = Money.q(annuity - interest)
            if i == term_months:  # корректировка последнего платежа
                principal_part = balance
                annuity_payment = Money.q(principal_part + interest)
            else:
                annuity_payment = annuity
            balance = Money.q(balance - principal_part)

            total_monthly = Money.q(annuity_payment + service_fee_monthly)
            schedule.append({
                'installment': i,
                'due_date': (current + timedelta(days=30*i)).date().isoformat(),
                'interest': Money.s(interest),
                'principal': Money.s(principal_part),
                'annuity_payment': Money.s(annuity_payment),
                'service_fee': Money.s(service_fee_monthly),
                'events_included': events_per_month,
                'total_due': Money.s(total_monthly),
                'balance_after': Money.s(balance)
            })

        contract = {
            'lease_id': lease_id,
            'yacht': yacht_name,
            'lessor': self.lessor,
            'lessee': os.getenv('LESSEE_ACCOUNT', 'US4DT:BANSHEE_CORP'),
            'escrow': self.hospi.account,
            'currency': CURRENCY,
            'start_date': start_date.isoformat(),
            'end_date': end_date.isoformat(),
            'total_price': Money.s(total_price),
            'advance_percent': f"{advance_percent*100:.2f}%",
            'advance_amount': Money.s(advance),
            'principal_financed': Money.s(principal),
            'term_months': term_months,
            'rate_annual': f"{rate_annual*100:.2f}%",
            'service_fee_monthly': Money.s(service_fee_monthly),
            'events_per_month': events_per_month,
            'schedule': schedule
        }
        return contract

    def generate_contract_text(self, contract: Dict[str, Any]) -> str:
        return f"""
═══════════════════════════════════════════════════════════════
⛴️ US4DT YACHT LEASING CONTRACT (HOSPI ESCROW)
═══════════════════════════════════════════════════════════════
📄 Lease ID: {contract['lease_id']}
🛥️ Yacht:   {contract['yacht']}

Lessor:   {contract['lessor']}
Lessee:   {contract['lessee']}
Escrow:   {contract['escrow']}
Currency: {contract['currency']}

Start:    {contract['start_date']}
End:      {contract['end_date']}

Total Price:        {contract['total_price']} {contract['currency']}
Advance ({contract['advance_percent']}): {contract['advance_amount']} {contract['currency']}
Financed Principal: {contract['principal_financed']} {contract['currency']}
Term: {contract['term_months']} months @ {contract['rate_annual']} p.a.
Service Fee: {contract['service_fee_monthly']} {contract['currency']} / month
Events Included: {contract['events_per_month']} per month

Payment Schedule (first 5 rows):
{chr(10).join([f"  #{r['installment']:02d} | due {r['due_date']} | int {r['interest']} | princ {r['principal']} | fee {r['service_fee']} | total {r['total_due']}" for r in contract['schedule'][:5]])}
...
═══════════════════════════════════════════════════════════════
"""


def demo_create_leasing():
    leasing = YachtLeasing()
    yacht = os.getenv('YACHT_NAME', 'Banshee Queen 88')
    total = Decimal(os.getenv('YACHT_TOTAL', '1200000'))  # 1.2M US4DT
    advance_pct = Decimal(os.getenv('YACHT_ADVANCE_PCT', '0.20'))
    term = int(os.getenv('YACHT_TERM_MONTHS', '24'))
    rate = Decimal(os.getenv('YACHT_RATE_ANNUAL', '0.12'))  # 12% годовых
    service_fee = Decimal(os.getenv('YACHT_SERVICE_FEE', '2500'))

    contract = leasing.create_contract(
        yacht_name=yacht,
        total_price=total,
        advance_percent=advance_pct,
        term_months=term,
        rate_annual=rate,
        service_fee_monthly=service_fee,
        events_per_month=int(os.getenv('YACHT_EVENTS_PER_MONTH', '2'))
    )

    # Hospi удерживает аванс и первый платёж до подтверждения услуги
    leasing.hospi.hold(contract['lease_id'], Decimal(contract['advance_amount']))

    # Сохраняем артефакты
    base = f"yacht_leasing_{contract['lease_id']}"
    with open(f"{base}.json", 'w', encoding='utf-8') as f:
        json.dump(contract, f, ensure_ascii=False, indent=2)
    with open(f"{base}.txt", 'w', encoding='utf-8') as f:
        f.write(YachtLeasing().generate_contract_text(contract))

    print(YachtLeasing().generate_contract_text(contract))
    print(f"📄 Saved: {base}.json, {base}.txt")

if __name__ == '__main__':
    demo_create_leasing()
