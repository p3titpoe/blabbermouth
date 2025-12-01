import tkinter as tk
from tkinter import ttk
from tkinter.messagebox import showerror
from tkinter.filedialog import askdirectory
from gui.logic import place_window
from logic.db_models import get_script_list,Clones
from logic.config import Config
from logic.signaling import subscribe,emit,unsubscribe
from logic.helpers import ImgCache,RenderSignalObject,SignalBusMsg
from json import dumps
from pathlib import Path



class BaseTTKDialog(tk.Toplevel):
    """
      Custom ttk based dialog
      Based on this:
      https://rodstephensbooks.com/custom_dialog.html
    """

    def __init__(self, master, buttons:str='OkCancel' , **kwargs):
        super().__init__(master, **kwargs)
        self.result = None
        self._init_growth = False
        self._init_pos = []
        self.configure(bg='#33393b')
        self.transient(master)


        self.dlg_body = ttk.Frame(self)
        self.dlg_footer = ttk.Frame(self)
        self.dlg_body.grid(column=0, row=0, sticky='news')
        self.dlg_footer.grid(column=0, row=1, sticky='news')

        if buttons == 'OkCancel':
            self.btn_ok = ttk.Button(self.dlg_footer, text="OK", width=20, command=self._on_ok)
            self.btn_cancel = ttk.Button(self.dlg_footer, text="Cancel", width=20, command=self._on_cancel)
            self.btn_ok.grid(column=0, row=0, sticky='news', pady=8, padx=(8, 2))
            self.btn_cancel.grid(column=1, row=0, sticky='news', pady=8, padx=(2, 8))

        elif buttons == 'YesNo':
            self.btn_ok = ttk.Button(self.dlg_footer, text="Yes", width=20, command=self._on_ok)
            self.btn_deny = ttk.Button(self.dlg_footer, text="No", width=20, command=self._on_cancel)
            self.btn_ok.grid(column=0, row=0, sticky='news', pady=8, padx=(8, 2))
            self.btn_cancel.grid(column=1, row=0, sticky='news', pady=8, padx=(2, 8))

        elif buttons == 'Ok':
            self.btn_ok = ttk.Button(self.dlg_footer, text="Ok", width=20, command=self._on_ok)
            self.btn_ok.grid(column=0, row=0,columnspan=2, sticky='news', pady=8, padx=(8, 2))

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

    def _pre_close_hook(self):
        pass

    def _on_cancel(self):
        self._pre_close_hook()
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
        self.cmb.bind("<<ComboboxSelected>>",self._on_list_chose)
        self.cmb.pack(fill='both',expand=True,pady=5,padx=5)
        return self.cmb

    def _on_list_chose(self,event):
        self._on_ok()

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
        self.resizable(False,True)
        # self.title = "New Empty Script"

    def make_body(self,parent):
        self._listnr = 0
        p_section = Config.by_name('paths')



        lbl_script=ttk.Label(parent,text="Script Label",image=ImgCache.get_image('script'),compound='left')
        lbl_script.grid(column=0, row=self._listnr,sticky='news',padx=5,pady=10)
        self._listnr += 1
        self.name_e = ttk.Entry(parent,width=30)
        self.name_e.grid(column=0,row=self._listnr,sticky='news',padx=5,pady=5)
        self._listnr += 1
        sep = ttk.Separator(parent,orient='horizontal')
        sep.grid(column=0,row=self._listnr,sticky='news',padx=5)
        self._listnr += 1
        lbl_workdir= ttk.Label(parent,image=ImgCache.get_image('paths'),text="Working Directory",compound='left')
        lbl_workdir.grid(column=0, row=self._listnr,sticky='news',padx=5,pady=10)
        self._listnr += 1
        self.wkd = ttk.Frame(parent)
        self.workdir_entry = ttk.Entry(self.wkd)
        self.workdir_entry.insert(tk.END,p_section.by_name('work_folder').value)
        self.workdir_entry.pack(side='left',fill='x', expand=True)
        self.btn_dlg = ttk.Button(self.wkd,image=ImgCache.get_image('paths'),command= self.change_working_dir)
        self.btn_dlg.pack(side='right')
        self.wkd.grid(column=0, row=self._listnr,sticky='news',padx=5,pady=10)
        self._listnr += 1
        sep = ttk.Separator(parent, orient='horizontal')
        sep.grid(column=0, row=self._listnr, sticky='news', padx=5)
        self._listnr += 1
        lbl_roles=ttk.Label(parent,text="Roles",image=ImgCache.get_image('roles'),compound='left')
        lbl_roles.grid(column=0, row=self._listnr,sticky='news',padx=5,pady=10)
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

    def change_working_dir(self):
        p_section = Config.by_name('paths')
        path = askdirectory(initialdir=p_section.by_name('work_folder').value)
        if path:
            self.workdir_entry.delete(0,tk.END)
            self.workdir_entry.insert(tk.END, path)


    def validate(self):
        has_title = False
        has_one_valid_role = False
        has_valid_dir = False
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

        chk_path = Path(self.workdir_entry.get())
        if chk_path.exists():
            has_valid_dir = True

        if has_title and has_one_valid_role and has_valid_dir:
            out = True
            self.result = {'label':self.name_e.get(),
                           'workdir':self.workdir_entry.get(),
                           'chars':dumps(role_list)}
        return out

class RenderProgress(BaseTTKDialog):
    def __init__(self, master,msg:str,rndr:SignalBusMsg ,**kwargs):
        self.msg = msg
        self._rndr = rndr
        self._update_calls = 0
        super().__init__(master,buttons='Ok', **kwargs)
        self.geometry("300x120")
        self.transient(master)
        self.bar_increment = 100/len(self._rndr.data[0])
        if len(self._rndr.msg_option) != 0 and 'role' in self._rndr.msg_option:
            self.msg += f" ROLE: {self._rndr.msg_option['role']}"
        subscribe('RenderDialog','dialog-update-bus',self.update_progress)
        # self.show()


    def make_body(self, parent):
        self.msg_lbl = ttk.Label(parent,text=self.msg)
        self.msg_lbl.pack(fill='both',padx=5)
        self.prog = ttk.Progressbar(parent,orient='horizontal',mode='determinate',value=0)
        self.prog.pack(fill='x')
        # self.prog.start(25)
        return self.prog

    def _pre_close_hook(self):
        unsubscribe('RenderDialog')

    def update_progress(self,msg:SignalBusMsg):
        self._update_calls += 1
        self.prog.step(self.bar_increment)
        if self._update_calls == len(self._rndr.data[0]):
            self.msg_lbl['text'] = "Finished!"
            self.prog['value'] = 100
        # self.prog['value'] = self._update_calls * self.bar_incremen

class AskString(BaseTTKDialog):
    def __init__(self, master,msg:str ,**kwargs):
        self.msg = msg
        super().__init__(master, **kwargs)
        self.geometry("300x120")
        self.transient(master)

    def make_body(self, parent):
        msg_lbl = ttk.Label(parent,text=self.msg)
        msg_lbl.pack(fill='both',padx=5)
        self.askentry = ttk.Entry(parent)
        self.askentry.pack(fill='x')
        return self.askentry

    def validate(self):
        out = False

        if self.askentry.get() != "":
            self.result = self.askentry.get()
            out = True

        return out

class AskList(BaseTTKDialog):
    def __init__(self, master,msg:str,opts:list ,**kwargs):
        self.msg = msg
        self._list_options = opts
        super().__init__(master ,**kwargs)
        self.geometry("300x120")
        self.transient(master)
        self.show()


    def make_body(self, parent):
        msg_lbl = ttk.Label(parent,text=self.msg)
        msg_lbl.pack(fill='both',padx=5)
        self.askentry = ttk.Combobox(parent,values=self._list_options,state='readonly')
        self.askentry.current(0)
        self.askentry.bind('<<ComboboxSelected>>',self._on_cb_sel)
        self.askentry.pack(fill='x')
        return self.askentry

    def _on_cb_sel(self,event):
        self._on_ok()

    def validate(self):
        out = False
        if self.askentry.get() != "":
            self.result = self.askentry.get()
            out = True
        return out

class ShowInfo(BaseTTKDialog):
    def __init__(self, master,msg:str ,**kwargs):
        self.msg = msg
        super().__init__(master ,**kwargs)
        self.show()


    def make_body(self, parent):
        msg_lbl = ttk.Label(parent,text=self.msg)
        msg_lbl.pack(fill='both',padx=5)
        return msg_lbl


def mkDialog(msg:SignalBusMsg,root):
    lib= {'ShowInfo':ShowInfo,}

    if msg.event_name in lib:
        dlg = lib[msg.event_name]
        dlg(root,msg=msg.data[0])
