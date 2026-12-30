"""Validation and farm business rules."""
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import sqlite3
from database import repository as repo

CROP_STATUSES = ("Planned","Growing","Ready","Harvested")
ACTIVITY_STATUSES = ("Pending","Completed")
EXPENSE_CATEGORIES = ("Seeds","Labour","Electricity","Equipment","Transport","Maintenance","Other")

def _text(value, label, minimum=1, maximum=120):
    value = str(value).strip()
    if not minimum <= len(value) <= maximum:
        raise ValueError(f"{label} must be {minimum}–{maximum} characters.")
    return value

def _number(value, label, minimum=0, maximum=1_000_000):
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError(f"Invalid {label}.") from None
    if not result.is_finite() or not Decimal(str(minimum)) <= result <= Decimal(str(maximum)):
        raise ValueError(f"{label} must be between {minimum} and {maximum}.")
    return result

def _money(value, label="Amount", positive=False):
    result = int((_number(value,label)*100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    if positive and result <= 0:
        raise ValueError(f"{label} must be greater than zero.")
    return result

def _date(value):
    try:
        return date.fromisoformat(str(value)).isoformat()
    except ValueError:
        raise ValueError("Enter a valid date.") from None

def _notes(value):
    return _text(value,"Notes",0,1000)

def _crop_id(crop_id):
    if crop_id not in {c["id"] for c in repo.crops()}:
        raise ValueError("Select an existing crop.")
    return crop_id

def crop_values(name, plot, area, planted, expected, status, notes=""):
    planted, expected = _date(planted), _date(expected)
    if expected < planted:
        raise ValueError("Expected harvest must be on or after planting date.")
    if status not in CROP_STATUSES:
        raise ValueError("Invalid crop status.")
    return (_text(name,"Crop name"),_text(plot,"Plot"),float(_number(area,"Area",0.01,100000)),planted,expected,status,_notes(notes))

def add_crop(*args):
    return repo.add_crop(crop_values(*args))

def edit_crop(crop_id,*args):
    if not repo.update_crop(crop_id,crop_values(*args)):
        raise ValueError("Crop not found.")

def add_activity(crop_id, kind, due, quantity, cost, notes="", status="Pending"):
    if kind not in ("Irrigation","Fertilizer") or status not in ACTIVITY_STATUSES:
        raise ValueError("Invalid activity type or status.")
    return repo.add_activity((_crop_id(crop_id),kind,_date(due),float(_number(quantity,"Quantity",0.01)),_money(cost,"Cost"),status,_notes(notes)))

def set_activity_status(record_id,status):
    if status not in ACTIVITY_STATUSES or not repo.change_activity(record_id,status):
        raise ValueError("Invalid status or missing activity.")

def add_harvest(crop_id, day, quantity, price, notes=""):
    quantity = _number(quantity,"Quantity",0.01)
    price_paise = _money(price,"Unit price")
    revenue = int((quantity*price_paise).quantize(Decimal("1"),rounding=ROUND_HALF_UP))
    return repo.add_harvest((_crop_id(crop_id),_date(day),float(quantity),price_paise,revenue,_notes(notes)))

def add_expense(day, category, amount, notes=""):
    if category not in EXPENSE_CATEGORIES:
        raise ValueError("Invalid expense category.")
    return repo.add_expense((_date(day),category,_money(amount,positive=True),_notes(notes)))

def delete_record(table,record_id):
    try:
        if not repo.delete_record(table,record_id):
            raise ValueError("Record not found.")
    except sqlite3.IntegrityError:
        raise ValueError("Remove associated activities and harvests before deleting this crop.") from None

def crops(): return repo.crops()
def activities(kind=None): return repo.activities(kind)
def harvests(): return repo.harvests()
def expenses(): return repo.expenses()
def dashboard(): return repo.dashboard()
def is_sample(): return repo.sample_mode()
def sample_available(): return repo.sample_available()
def clear_sample(): return repo.clear_sample()

def load_sample():
    today=date.today()
    d=lambda days:(today+timedelta(days=days)).isoformat()
    return repo.seed_sample({
        "crops":[("Dragon fruit","North field",2.0,d(-180),d(30),"Growing","Sample crop"),
                 ("Tomato","Greenhouse A",0.5,d(-90),d(12),"Ready","Sample crop"),
                 ("Banana","East field",1.5,d(-160),d(60),"Growing","Sample crop"),
                 ("Chilli","South field",0.75,d(-110),d(-10),"Harvested","Sample crop")],
        "activities":[(0,"Irrigation",d(0),450,0,"Pending","Sample task"),
                      (1,"Fertilizer",d(2),8,120000,"Pending","Sample task"),
                      (2,"Irrigation",d(4),600,0,"Pending","Sample task"),
                      (0,"Fertilizer",d(-5),15,180000,"Completed","Sample task"),
                      (1,"Irrigation",d(-8),300,45000,"Completed","Sample task")],
        "harvests":[(3,d(-65),100,2400,240000,"Sample sale"),
                    (3,d(-35),180,2800,504000,"Sample sale"),
                    (3,d(-5),320,3200,1024000,"Sample sale")],
        "expenses":[(d(-60),"Labour",90000,"Sample"),(d(-30),"Seeds",125000,"Sample"),(d(-3),"Electricity",210000,"Sample")]
    })
