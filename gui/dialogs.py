import tkinter as tk
from tkinter.simpledialog import Dialog
from tkinter import ttk
from tkinter.messagebox import showerror
from gui.helpers import place_window
from logic.db_models import get_script_list,Clones
from logic.config import Config
from logic.helpers import ImgCache
from json import dumps




class BaseTTKDialog(tk.Toplevel):
    """
      Custom ttk based dialog
      Based on this:
      https://rodstephensbooks.com/custom_dialog.html
    """

    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.result = None
        self._init_growth = False
        self._init_pos = []
        self.configure(bg='#33393b')
        self.dlg_body = ttk.Frame(self)
        self.dlg_footer = ttk.Frame(self)
        self.dlg_body.grid(column=0, row=0, sticky='news')
        self.dlg_footer.grid(column=0, row=1, sticky='news')

        self.btn_ok = ttk.Button(self.dlg_footer, text="OK", width=20, command=self._on_ok)
        self.btn_cancel = ttk.Button(self.dlg_footer, text="Cancel", width=20, command=self._on_cancel)
        self.btn_ok.grid(column=0, row=0, sticky='news', pady=8, padx=(8, 2))
        self.btn_cancel.grid(column=1, row=0, sticky='news', pady=8, padx=(2, 8))
        self.dlg_footer.columnconfigure(0, weight=1)
        self.dlg_footer.columnconfigure(1, weight=1)
        self.dlg_footer.rowconfigure(0, weight=1, minsize=15)

        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=3)
        self.rowconfigure(1, weight=0, minsize=15)

        wdgt = self.make_body(self.dlg_body)
        wdgt.focus_set()

        self.bind('<Escape>', self._on_close)
        self.grab_set()
        place_window(self,master)

    def _on_close(self, ev):
        self._on_cancel()

    def _on_ok(self):
        '''Validate the user's entries and close the dialog.'''
        if not self.validate():
            mb = showerror('Save Error',
                           'Could not create a new script.\nPlease check if:\n- a title is set\n-at least one role defined')
            return

        # Close the dialog.
        self.withdraw()
        self.update_idletasks()
        self._on_cancel()

    def _on_cancel(self):
        self.destroy()

    def show(self) -> dict:
        '''Display the dialog, wait for it to end, and return its results.'''
        self.wait_window()
        return self.result

    def grow(self, height):
        old_geo = self.winfo_geometry()
        print(old_geo)
        g, x, y = old_geo.split("+")
        if not self._init_growth:
            self._init_pos = [x, y]
            self._init_growth = True
        w, h = g.split("x")
        new_h = int(h) + 30
        x, y = self._init_pos
        new_geo = f"{w}x{new_h}+{x}+{y}"
        self.geometry(new_geo)

    def validate(self):
        return True

    def make_body(self, parent):
        """ Has to return the widget with primary focus"""
        pass

class ScriptSelectionTTKDialog(BaseTTKDialog):
    def __init__(self, master, **kwargs):
        self.sc_list = get_script_list()
        revv = {v: k for k, v in self.sc_list.items()}
        # self._values = [self.sc_list[k] for k in Config.inner_settings.by_name('script_history').value]
        self._values = [v for v in revv]
        self._trans = {i: revv[v] for i, v in enumerate(self._values)}
        super().__init__(master, **kwargs)

    def make_body(self,parent):
        lbl_script = ttk.Label(parent,text='Choose script : ',image=ImgCache.get_image('script'),compound='left')
        lbl_script.pack(fill='x',expand=True,pady=5,padx=5)
        sep = ttk.Separator(parent,orient='horizontal')
        sep.pack(fill='x',expand=True,pady=5,padx=5)
        self.cmb = ttk.Combobox(parent,values=self._values)
        self.cmb.current(0)
        self.cmb.pack(fill='both',expand=True,pady=5,padx=5)
        return self.cmb

    def validate(self):
        out = False
        rg = self.cmb.current()
        if rg in self._trans:
            idx = self._trans[rg]
            # print("IDX  ",idx)
            self.result = idx
            out = True
        return out

class ScripDialogLine(ttk.Frame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.lbl_role=ttk.Label(self,text='Role',image=ImgCache.get_image('roles'),compound='left')
        self.lbl_voice=ttk.Label(self,text='Voice',image=ImgCache.get_image('voices'),compound='left')
        self.title_e = ttk.Entry(self)
        self.cmb = ttk.Combobox(self,state='readonly', values=Clones.clones_list)
        self.cmb.current(0)
        self.btn_del = ttk.Button(self,image=ImgCache.get_image('close_small'), command=self._close_win)

        self.lbl_role.grid(column=0,row=0,sticky='nw',padx=5,pady=5)
        self.title_e.grid(column=1,row=0,sticky='ew',padx=5,pady=5)
        self.lbl_voice.grid(column=2,row=0,sticky='nw',padx=5,pady=5)
        self.cmb.grid(column=3,row=0,sticky='ew',padx=5,pady=5)
        self.btn_del.grid(column=4,row=0,sticky='ew',padx=5,pady=5)

        self.columnconfigure(0,weight=1,minsize=40)
        self.columnconfigure(1,weight=1,minsize=40)
        self.columnconfigure(2,weight=1,minsize=40)
        self.columnconfigure(3,weight=1,minsize=40)
        self.columnconfigure(3,weight=1,minsize=40)




    def _close_win(self):
        self.destroy()

    def save(self)->list:
        out = [self.title_e.get(),
               self.cmb.get()]
        if out[0] == "":
            out =[]
        return out

class EmptyScriptTTKDialog(BaseTTKDialog):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.geometry("610x480")
        self.transient(master)
        self.resizable(False,True)
        # self.title = "New Empty Script"

    def make_body(self,parent):
        self._listnr = 0

        lbl_script=ttk.Label(parent,text="Script Label",image=ImgCache.get_image('script'),compound='left')
        lbl_script.grid(column=0, row=self._listnr,sticky='news',padx=5,pady=10)
        self._listnr += 1
        sep = ttk.Separator(parent,orient='horizontal')
        sep.grid(column=0,row=self._listnr,sticky='news',padx=5)
        self._listnr += 1
        self.name_e = ttk.Entry(parent,width=30)
        self.name_e.grid(column=0,row=self._listnr,sticky='news',padx=5,pady=5)
        self._listnr += 1
        lbl_roles=ttk.Label(parent,text="Roles",image=ImgCache.get_image('roles'),compound='left')
        lbl_roles.grid(column=0, row=self._listnr,sticky='news',padx=5,pady=10)
        self._listnr += 1
        sep = ttk.Separator(parent,orient='horizontal')
        sep.grid(column=0,row=self._listnr,columnspan=2,sticky='news',padx=5)
        self._listnr += 1
        self._roles_fr = ttk.Frame(parent)
        self._roles_fr.grid(column=0,row=self._listnr,sticky='news',padx=5)

        self.add_role_line()
        self._listnr += 1

        self._btn = ttk.Button(parent, width=15, image=ImgCache.get_image('roles_add'), command=self.add_role_line)
        self._btn.grid(column=0,row=self._listnr, sticky="e")
        self._listnr += 1
        sep = ttk.Separator(parent,orient='horizontal')
        sep.grid(column=0,row=self._listnr,columnspan=2,sticky='ew',padx=5)
        self._listnr += 1

        return self.name_e

    def add_role_line(self):
        rl = ScripDialogLine(self._roles_fr)
        rl.pack(fill='x',side='top')
        actual_h = self._roles_fr.winfo_height()
        if actual_h >= 130:
            # print(actual_h)
            self.grow(actual_h)

    def validate(self):
        has_title = False
        has_one_valid_role = False
        out = False

        if self.name_e.get() != "":
            has_title = True

        role_list = {}
        for w in self._roles_fr.winfo_children():
            res = w.save()
            if len(res) == 2:
                role,voice = res
                if role not in role_list:
                    role_list[role] = voice

        if len(role_list) >0:
            has_one_valid_role = True

        if has_title and has_one_valid_role:
            out = True
            self.result = {'label':self.name_e.get(),
                           'chars':dumps(role_list)}
        return out


class NewEmptyScriptDialog(Dialog):
    def __init__(self, master, **kwargs):
        self._listnr = 0

        super().__init__(master, **kwargs)
        # self.configure(bg='#33393b')
        # self.geometry("320x240")
        # self.transient()
        self.resizable(False,False)
        self.title = "New Empty Script"
        # self.config(bg='#33393b')
    def body(self, master):
        lbl_name=ttk.Label(master,text="Name")
        lbl_name.grid(column=0,row=self._listnr,sticky='news',padx=5)
        self.name_e = ttk.Entry(master)
        self.name_e.grid(column=1,row=self._listnr,sticky='news',padx=5)
        self._listnr += 1
        sep = ttk.Separator(master,orient='horizontal')
        sep.grid(column=0,row=self._listnr,columnspan=2,sticky='news',padx=5)
        self._listnr += 1
        lbl_roles=ttk.Label(master,text="Roles")
        lbl_roles.grid(column=0,row=self._listnr,sticky='news',padx=5)
        self.roles_e = ttk.Entry(master)
        self.roles_e.grid(column=1,row=self._listnr,sticky='news',padx=5)
        self._listnr += 1
