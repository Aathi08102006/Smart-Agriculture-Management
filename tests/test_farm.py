import os
import sqlite3
import tempfile
import unittest
from datetime import date
from unittest.mock import patch
from database.connection import initialize_database,connect
from backend import farm_service as farm

class FarmTest(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        env=patch.dict(os.environ,{"AGRISMART_DB":tmp.name+"/test.db"})
        env.start()
        self.addCleanup(env.stop)
        initialize_database()
        self.today=date(2026,8,1)
        self.crop=farm.add_crop("Dragon fruit","Plot A",2,self.today,date(2026,9,1),"Growing")

    def test_crop_edit(self):
        farm.edit_crop(self.crop,"Dragon fruit","Plot B",2.5,self.today,date(2026,9,1),"Ready")
        self.assertEqual(farm.crops()[0]["plot"],"Plot B")
        self.assertEqual(farm.dashboard()["area"],2.5)

    def test_crop_validation(self):
        for values in [("", "Plot",1,self.today,self.today,"Growing"),
                       ("Chilli","Plot",-1,self.today,self.today,"Growing"),
                       ("Chilli","Plot",1,self.today,date(2026,7,1),"Growing"),
                       ("Chilli","Plot",1,self.today,self.today,"Other")]:
            with self.subTest(values=values),self.assertRaises(ValueError):
                farm.add_crop(*values)

    def test_irrigation_and_fertilizer(self):
        task=farm.add_activity(self.crop,"Irrigation",self.today,200,25)
        farm.add_activity(self.crop,"Fertilizer",self.today,5,120)
        self.assertEqual(farm.dashboard()["pending"],2)
        self.assertEqual(farm.dashboard()["cost_paise"],0)
        farm.set_activity_status(task,"Completed")
        self.assertEqual(farm.dashboard()["pending"],1)
        self.assertEqual(farm.dashboard()["cost_paise"],2500)
        farm.set_activity_status(task,"Pending")
        self.assertEqual(farm.dashboard()["cost_paise"],0)

    def test_sale_finances(self):
        farm.add_harvest(self.crop,self.today,7.5,100.25)
        farm.add_expense(self.today,"Electricity",50.20)
        task=farm.add_activity(self.crop,"Irrigation",self.today,2,10)
        farm.set_activity_status(task,"Completed")
        s=farm.dashboard()
        self.assertEqual(s["revenue_paise"],75188)
        self.assertEqual(s["cost_paise"],6020)
        self.assertEqual(s["profit_paise"],69168)
        self.assertEqual(s["monthly"][0]["revenue_paise"],75188)

    def test_delete_related_records(self):
        task=farm.add_activity(self.crop,"Irrigation",self.today,10,1)
        with self.assertRaises(ValueError):
            farm.delete_record("crops",self.crop)
        farm.delete_record("activities",task)
        farm.delete_record("crops",self.crop)
        self.assertEqual(farm.crops(),[])

    def test_invalid_inputs(self):
        for value in (-1,float("nan"),float("inf"),"abc"):
            with self.subTest(value=value),self.assertRaises(ValueError):
                farm.add_expense(self.today,"Labour",value)
        with self.assertRaises(ValueError):
            farm.add_activity(999,"Irrigation",self.today,5,0)
        with self.assertRaises(ValueError):
            farm.set_activity_status(1,"Invalid")
        with self.assertRaises(ValueError):
            farm.delete_record("invalid",1)

    def test_persistence_and_parameters(self):
        row=farm.add_expense(self.today,"Other",100,"Farmer's text; SELECT 1")
        initialize_database()
        self.assertEqual(farm.expenses()[0]["id"],row)
        self.assertEqual(farm.expenses()[0]["notes"],"Farmer's text; SELECT 1")

    def test_sample_only_empty_and_reset(self):
        self.assertFalse(farm.load_sample())
        self.assertFalse(farm.clear_sample())
        farm.delete_record("crops",self.crop)
        self.assertTrue(farm.load_sample())
        self.assertTrue(farm.is_sample())
        self.assertEqual(len(farm.crops()),4)
        self.assertFalse(farm.load_sample())
        self.assertTrue(farm.clear_sample())
        self.assertFalse(farm.is_sample())
        self.assertEqual(farm.dashboard()["revenue_paise"],0)
        self.assertFalse(farm.load_sample())

    def test_db_constraint(self):
        with self.assertRaises(sqlite3.IntegrityError):
            with connect() as db:
                db.execute("INSERT INTO activities(crop_id,kind,due_date,quantity,cost_paise,status) VALUES(999,'Irrigation','2026-08-01',5,0,'Pending')")

if __name__=="__main__":
    unittest.main()
