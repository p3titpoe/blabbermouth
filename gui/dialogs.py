from tkinter.simpledialog import Dialog
from tkinter import ttk
from logic.db_models import get_script_list
from logic.config import Config

class ScriptSelectionDialog(Dialog):
    def __init__(self, master, **kwargs):
        # kwargs['title'] = "Select Script"
        # kwargs['text'] = ""
        # kwargs['bitmap'] = ""
        # kwargs['default'] = ""
        # kwargs['strings'] = ""
        self.sc_list = get_script_list()
        revv = {v: k for k, v in self.sc_list.items()}
        # self._values = [self.sc_list[k] for k in Config.inner_settings.by_name('script_history').value]
        self._values = [v for v in revv]
        self._trans = {i: revv[v] for i, v in enumerate(self._values)}
        super().__init__(master, **kwargs)

    def body(self,master):
        self.cmb = ttk.Combobox(master,values=self._values)
        self.cmb.current(0)
        self.cmb.pack(fill='both')
        return self.cmb

    def apply(self):
        idx = self._trans[self.cmb.current()]
        print("IDX  ",idx)
        self.result = idx
