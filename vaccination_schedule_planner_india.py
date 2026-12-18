"""Vaccination schedule planner (India, educational).

Given a child's date of birth, lists common Universal Immunisation
Programme milestones with due dates and status. Always confirm the
current schedule with your paediatrician or government health centre;
schedules are updated from time to time.
"""
from dataclasses import dataclass
from datetime import date, timedelta

# (vaccine, age in days when due, note)
SCHEDULE = [
    ("BCG", 0, "At birth"),
    ("Hepatitis B (birth dose)", 0, "Within 24 hours of birth"),
    ("OPV-0", 0, "At birth"),
    ("Pentavalent-1 + OPV-1 + RVV-1 + fIPV-1", 42, "6 weeks"),
    ("Pentavalent-2 + OPV-2 + RVV-2", 70, "10 weeks"),
    ("Pentavalent-3 + OPV-3 + RVV-3 + fIPV-2", 98, "14 weeks"),
    ("MR-1 + JE-1 + Vitamin A-1", 270, "9-12 months"),
    ("DPT booster-1 + MR-2 + OPV booster", 480, "16-24 months"),
    ("DPT booster-2", 1825, "5-6 years"),
    ("Td", 3650, "10 years"),
    ("Td", 5840, "16 years"),
]


@dataclass
class DueItem:
    vaccine: str
    due_date: date
    note: str
    status: str
    days_left: int


def build_schedule(date_of_birth, today=None, grace_days=30):
    today = today or date.today()
    items = []
    for vaccine, age_days, note in SCHEDULE:
        due = date_of_birth + timedelta(days=age_days)
        days_left = (due - today).days
        if days_left > grace_days:
            status = "upcoming"
        elif days_left >= 0:
            status = "due soon"
        elif days_left >= -grace_days:
            status = "due now / recently due"
        else:
            status = "past due - check records"
        items.append(DueItem(vaccine, due, note, status, days_left))
    return items


def next_due(items):
    for item in items:
        if item.days_left >= -30:
            return item
    return None


def age_text(date_of_birth, today=None):
    today = today or date.today()
    days = (today - date_of_birth).days
    if days < 0:
        return "not born yet"
    years, remainder = divmod(days, 365)
    months = remainder // 30
    if years:
        return f"{years} year(s), {months} month(s)"
    if months:
        return f"{months} month(s), {remainder % 30} day(s)"
    return f"{days} day(s)"


def format_schedule(child_name, date_of_birth, today=None):
    items = build_schedule(date_of_birth, today)
    lines = [f"Vaccination planner for {child_name}",
             f"Age today: {age_text(date_of_birth, today)}"]
    for item in items:
        lines.append(f"  {item.due_date.isoformat()}  {item.vaccine:42s}"
                     f" {item.note:28s} [{item.status}]")
    upcoming = next_due(items)
    if upcoming:
        lines.append(f"Next milestone: {upcoming.vaccine} on "
                     f"{upcoming.due_date.isoformat()}")
    lines.append("Confirm dates with your doctor/health centre.")
    return "\n".join(lines)


def reminder_dates(item, lead_days=(7, 1)):
    return [item.due_date - timedelta(days=d) for d in lead_days]


if __name__ == "__main__":
    dob = date(2025, 6, 15)
    print(format_schedule("Aarav", dob, today=date(2026, 12, 18)))
    print("Reminders for next:", reminder_dates(next_due(
        build_schedule(dob, today=date(2026, 12, 18)))))
