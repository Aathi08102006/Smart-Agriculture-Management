"""All database operations use parameterized SQL; table names are allowlisted."""
from database.connection import connect

def _insert(sql, values):
    with connect() as db:
        return db.execute(sql, values).lastrowid

def _rows(sql, params=()):
    with connect() as db:
        return [dict(r) for r in db.execute(sql, params)]

def _change(sql, params):
    with connect() as db:
        return db.execute(sql, params).rowcount == 1

def add_crop(values):
    return _insert("INSERT INTO crops(name,plot,area,planted,expected_harvest,status,notes) VALUES(?,?,?,?,?,?,?)", values)

def update_crop(crop_id, values):
    return _change("UPDATE crops SET name=?,plot=?,area=?,planted=?,expected_harvest=?,status=?,notes=? WHERE id=?", (*values,crop_id))

def crops():
    return _rows("SELECT * FROM crops ORDER BY id DESC")

def add_activity(values):
    return _insert("INSERT INTO activities(crop_id,kind,due_date,quantity,cost_paise,status,notes) VALUES(?,?,?,?,?,?,?)", values)

def activities(kind=None):
    sql = "SELECT a.*,c.name AS crop_name,c.plot FROM activities a JOIN crops c ON a.crop_id=c.id"
    return _rows(sql + (" WHERE a.kind=?" if kind else "") + " ORDER BY a.due_date, a.id", (kind,) if kind else ())

def change_activity(activity_id, status):
    return _change("UPDATE activities SET status=? WHERE id=?", (status,activity_id))

def add_harvest(values):
    return _insert("INSERT INTO harvests(crop_id,harvest_date,quantity,price_paise,revenue_paise,notes) VALUES(?,?,?,?,?,?)", values)

def harvests():
    return _rows("SELECT h.*,c.name AS crop_name,c.plot FROM harvests h JOIN crops c ON h.crop_id=c.id ORDER BY h.harvest_date DESC,h.id DESC")

def add_expense(values):
    return _insert("INSERT INTO expenses(expense_date,category,amount_paise,notes) VALUES(?,?,?,?)", values)

def expenses():
    return _rows("SELECT * FROM expenses ORDER BY expense_date DESC,id DESC")

def delete_record(table, record_id):
    if table not in ("crops","activities","harvests","expenses"):
        raise ValueError("Invalid record type.")
    return _change(f"DELETE FROM {table} WHERE id=?", (record_id,))

def dashboard():
    with connect() as db:
        active = db.execute("SELECT COUNT(*) AS count, COALESCE(SUM(area),0) AS area FROM crops WHERE status IN ('Growing','Ready')").fetchone()
        pending = db.execute("SELECT COUNT(*) FROM activities WHERE status='Pending'").fetchone()[0]
        revenue = db.execute("SELECT COALESCE(SUM(revenue_paise),0) FROM harvests").fetchone()[0]
        expenses_total = db.execute("SELECT COALESCE(SUM(amount_paise),0) FROM expenses").fetchone()[0]
        activity_cost = db.execute("SELECT COALESCE(SUM(cost_paise),0) FROM activities WHERE status='Completed'").fetchone()[0]
        monthly = [dict(row) for row in db.execute("""
          SELECT month,SUM(revenue) AS revenue_paise,SUM(cost) AS cost_paise FROM (
          SELECT substr(harvest_date,1,7) AS month,revenue_paise AS revenue,0 AS cost FROM harvests
          UNION ALL SELECT substr(expense_date,1,7),0,amount_paise FROM expenses
          UNION ALL SELECT substr(due_date,1,7),0,cost_paise FROM activities WHERE status='Completed'
          ) GROUP BY month ORDER BY month
        """)]
        return {"active":active["count"],"area":active["area"],"pending":pending,"revenue_paise":revenue,
                "cost_paise":expenses_total+activity_cost,"profit_paise":revenue-expenses_total-activity_cost,"monthly":monthly}

def sample_available():
    return not bool(_rows("SELECT 1 FROM settings WHERE key='demo'"))

def sample_mode():
    return bool(_rows("SELECT value FROM settings WHERE key='demo' AND value='1'"))

def seed_sample(rows):
    """Seed only an empty database once, in a single transaction."""
    with connect() as db:
        db.execute("BEGIN IMMEDIATE")
        if db.execute("SELECT 1 FROM settings WHERE key='demo'").fetchone() or any(
            db.execute(f"SELECT 1 FROM {t} LIMIT 1").fetchone() for t in ("crops","activities","harvests","expenses")):
            return False
        ids = []
        for crop in rows["crops"]:
            ids.append(db.execute("INSERT INTO crops(name,plot,area,planted,expected_harvest,status,notes) VALUES(?,?,?,?,?,?,?)", crop).lastrowid)
        for index,*values in rows["activities"]:
            db.execute("INSERT INTO activities(crop_id,kind,due_date,quantity,cost_paise,status,notes) VALUES(?,?,?,?,?,?,?)", (ids[index],*values))
        for index,*values in rows["harvests"]:
            db.execute("INSERT INTO harvests(crop_id,harvest_date,quantity,price_paise,revenue_paise,notes) VALUES(?,?,?,?,?,?)", (ids[index],*values))
        for values in rows["expenses"]:
            db.execute("INSERT INTO expenses(expense_date,category,amount_paise,notes) VALUES(?,?,?,?)", values)
        db.execute("INSERT INTO settings VALUES('demo','1')")
        return True

def clear_sample():
    """Only a database explicitly marked as sample data may be reset."""
    with connect() as db:
        db.execute("BEGIN IMMEDIATE")
        if not db.execute("SELECT 1 FROM settings WHERE key='demo' AND value='1'").fetchone():
            return False
        for table in ("activities","harvests","expenses","crops"):
            db.execute(f"DELETE FROM {table}")
        db.execute("UPDATE settings SET value='0' WHERE key='demo'")
        return True
