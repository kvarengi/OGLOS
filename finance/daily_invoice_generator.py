#!/usr/bin/env python3
"""
Daily Invoice Generator for Contributors

Author: Maestro Claude
Version: 0.01

Функции:
- Загрузка списков контрибуторов из sources (JSON/SQLite/ENV)
- Расчет дневных начислений (ставка * часы, бонусы, удержания)
- Генерация счетов (JSON + TXT) в каталоге invoices/YYYY-MM-DD/
- Итоговый сводный отчет
- CLI: dry-run / generate / summary

ENV:
- INVOICE_BASE_DIR (default: invoices)
- DEFAULT_DAILY_RATE (руб) (default: 3000)
- DEFAULT_HOURLY_RATE (руб/час) (default: 600)
"""

import os
import sys
import json
import sqlite3
from dataclasses import dataclass, asdict
from datetime import datetime, date
from typing import List, Dict, Any, Optional
from decimal import Decimal, ROUND_HALF_UP

BASE_DIR = os.getenv("INVOICE_BASE_DIR", "invoices")
DEFAULT_DAILY_RATE = Decimal(os.getenv("DEFAULT_DAILY_RATE", "3000"))
DEFAULT_HOURLY_RATE = Decimal(os.getenv("DEFAULT_HOURLY_RATE", "600"))

@dataclass
class Contributor:
    username: str
    full_name: str
    role: str
    wallet: str
    daily_rate: Decimal
    hourly_rate: Decimal

@dataclass
class WorkLog:
    username: str
    hours: Decimal
    tasks: List[str]
    bonuses: Decimal = Decimal("0")
    deductions: Decimal = Decimal("0")

@dataclass
class Invoice:
    invoice_id: str
    username: str
    full_name: str
    role: str
    wallet: str
    date: str
    hours: str
    rate_hourly: str
    base_amount: str
    bonuses: str
    deductions: str
    total_amount: str
    currency: str = "RUB"

# --- Sources ---------------------------------------------------------------

def load_contributors() -> List[Contributor]:
    """Загружает контрибуторов из JSON (fallback: ENV демо)."""
    path = os.path.join("finance", "contributors.json")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        result: List[Contributor] = []
        for c in data.get("contributors", []):
            result.append(Contributor(
                username=c["username"],
                full_name=c.get("full_name", c["username"]),
                role=c.get("role", "contributor"),
                wallet=c.get("wallet", ""),
                daily_rate=Decimal(str(c.get("daily_rate", str(DEFAULT_DAILY_RATE)))).quantize(Decimal("0.01")),
                hourly_rate=Decimal(str(c.get("hourly_rate", str(DEFAULT_HOURLY_RATE)))).quantize(Decimal("0.01")),
            ))
        return result
    # Fallback demo list
    return [
        Contributor("dimematch", "Dime Match", "architect", "@dimematch", DEFAULT_DAILY_RATE, DEFAULT_HOURLY_RATE),
        Contributor("admin", "Admin", "ops", "@admin", DEFAULT_DAILY_RATE, DEFAULT_HOURLY_RATE)
    ]

def load_worklogs(day: date) -> List[WorkLog]:
    """Загрузка логов работ за день (fallback demo)."""
    logs_path = os.path.join("finance", "worklogs", f"{day.isoformat()}.json")
    if os.path.exists(logs_path):
        with open(logs_path, "r", encoding="utf-8") as f:
            raw = json.load(f)
        result: List[WorkLog] = []
        for w in raw.get("worklogs", []):
            result.append(WorkLog(
                username=w["username"],
                hours=Decimal(str(w.get("hours", "0"))).quantize(Decimal("0.01")),
                tasks=w.get("tasks", []),
                bonuses=Decimal(str(w.get("bonuses", "0"))).quantize(Decimal("0.01")),
                deductions=Decimal(str(w.get("deductions", "0"))).quantize(Decimal("0.01")),
            ))
        return result
    # Fallback demo logs
    return [
        WorkLog("dimematch", Decimal("6.5"), ["EVA theme", "OGL module", "Security fixes"], bonuses=Decimal("500")),
        WorkLog("admin", Decimal("3.0"), ["Cloud orchestration"], deductions=Decimal("200")),
    ]

# --- Business Logic --------------------------------------------------------

def compute_invoice(contributor: Contributor, worklog: WorkLog, day: date) -> Invoice:
    hours = worklog.hours
    base_amount = (hours * contributor.hourly_rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    total = (base_amount + worklog.bonuses - worklog.deductions).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    inv_id = f"INV-{day.strftime('%Y%m%d')}-{contributor.username}"
    return Invoice(
        invoice_id=inv_id,
        username=contributor.username,
        full_name=contributor.full_name,
        role=contributor.role,
        wallet=contributor.wallet,
        date=day.isoformat(),
        hours=str(hours),
        rate_hourly=str(contributor.hourly_rate),
        base_amount=str(base_amount),
        bonuses=str(worklog.bonuses),
        deductions=str(worklog.deductions),
        total_amount=str(total),
    )

# --- IO --------------------------------------------------------------------

def ensure_dir(path: str):
    os.makedirs(path, exist_ok=True)

def write_invoice_files(inv: Invoice, out_dir: str, tasks: List[str]):
    ensure_dir(out_dir)
    # JSON
    with open(os.path.join(out_dir, f"{inv.invoice_id}.json"), "w", encoding="utf-8") as f:
        json.dump(asdict(inv) | {"tasks": tasks}, f, ensure_ascii=False, indent=2)
    # TXT
    lines = [
        "═"*62,
        "📄 INVOICE",
        "═"*62,
        f"🧾 Invoice:   {inv.invoice_id}",
        f"📅 Date:      {inv.date}",
        f"👤 User:      @{inv.username} ({inv.full_name})",
        f"🏷️ Role:      {inv.role}",
        f"👛 Wallet:    {inv.wallet}",
        "",
        f"⏱️ Hours:     {inv.hours}",
        f"💵 Rate/h:    {inv.rate_hourly} {inv.currency}",
        f"💰 Base:      {inv.base_amount} {inv.currency}",
        f"🎁 Bonuses:   {inv.bonuses} {inv.currency}",
        f"➖ Deductions: {inv.deductions} {inv.currency}",
        "—"*62,
        f"✅ TOTAL:     {inv.total_amount} {inv.currency}",
        "",
        "🗒️ Tasks:",
    ]
    for t in tasks:
        lines.append(f" - {t}")
    with open(os.path.join(out_dir, f"{inv.invoice_id}.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

# --- CLI -------------------------------------------------------------------

def run_generate(day: date, dry_run: bool = False) -> Dict[str, Any]:
    contributors = {c.username: c for c in load_contributors()}
    logs = load_worklogs(day)
    invoices: List[Invoice] = []
    for w in logs:
        c = contributors.get(w.username)
        if not c:
            continue
        inv = compute_invoice(c, w, day)
        invoices.append(inv)
        if not dry_run:
            out_dir = os.path.join(BASE_DIR, day.isoformat())
            write_invoice_files(inv, out_dir, w.tasks)
    summary = {
        "date": day.isoformat(),
        "count": len(invoices),
        "total": str(sum(Decimal(i.total_amount) for i in invoices)),
        "invoices": [asdict(i) for i in invoices]
    }
    if not dry_run:
        ensure_dir(os.path.join(BASE_DIR, day.isoformat()))
        with open(os.path.join(BASE_DIR, day.isoformat(), "summary.json"), "w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
    return summary

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Daily invoice generator")
    parser.add_argument("command", choices=["dry-run", "generate", "summary"], help="Command to run")
    parser.add_argument("--date", dest="date_str", default=date.today().isoformat())
    args = parser.parse_args()

    d = date.fromisoformat(args.date_str)
    if args.command == "dry-run":
        res = run_generate(d, dry_run=True)
        print(json.dumps(res, ensure_ascii=False, indent=2))
    elif args.command == "generate":
        res = run_generate(d, dry_run=False)
        print(json.dumps(res, ensure_ascii=False, indent=2))
    elif args.command == "summary":
        path = os.path.join(BASE_DIR, d.isoformat(), "summary.json")
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                print(f.read())
        else:
            print(json.dumps({"error": "No summary for date"}, ensure_ascii=False))

if __name__ == "__main__":
    main()
