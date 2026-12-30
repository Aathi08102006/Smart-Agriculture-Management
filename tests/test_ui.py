import os
import tempfile
import unittest
from unittest.mock import patch
try:
    from streamlit.testing.v1 import AppTest
except ImportError:
    AppTest=None

@unittest.skipIf(AppTest is None, "Streamlit is not installed.")
class UITest(unittest.TestCase):
    def test_all_pages_and_demo(self):
        with tempfile.TemporaryDirectory() as tmp,patch.dict(os.environ,{"AGRISMART_DB":tmp+"/ui.db"}):
            app=AppTest.from_file("app.py",default_timeout=20).run()
            self.assertFalse(app.exception)
            next(button for button in app.button if button.label=="Load sample farm").click().run()
            self.assertFalse(app.exception)
            for page in ("Crop management","Irrigation","Fertilizer","Harvest & sales","Expenses","Overview"):
                app.sidebar.radio[0].set_value(page).run()
                self.assertFalse(app.exception, page)
