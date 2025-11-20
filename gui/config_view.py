import tkinter as tk
from tkinter import ttk
from tkinter.simpledialog import askstring
from logic.helpers import ScriptUpdaterObject,icon_set,ImgCache,SignalBusMsg
from logic import signaling as sig
from logic.db_models import ScriptLineModel
from logic.config import Config,ConfigSetting,ConfigSection

trans_lib = {str:ttk.Entry,
             list:ttk.Combobox,
             bool:ttk.Checkbutton,
             int: ttk.Spinbox,
             float:ttk.Entry,
            }
conf_lib ={ttk.Entry:None,
           ttk.Combobox:{'values':[]},
           ttk.Checkbutton:None,
           ttk.Spinbox:None,
}


icon_lib = {'paths':'folders',
            'system':'computer'}

class SettingView(ttk.Frame):
    def __init__(self, master,sett:ConfigSetting, **kwargs):
        super().__init__(master, **kwargs)
        self._cfg:ConfigSetting = sett

        self.name = ttk.Label(self,text=self._cfg.name)
        el_type = type(self._cfg.value)
        element = trans_lib[el_type]
        self.value = element(self)
        self._make_value_entry(element)
        self.name.grid(column=0,row=0,sticky="news")
        self.value.grid(column=1,row=0,sticky="news")

        self.rowconfigure(0,weight=1)


    def _make_value_entry(self,element):
        if element in [ttk.Entry]:
            self.value.insert(tk.END,self._cfg.value)

        elif element in [ttk.Combobox]:
            self.value.config(values=self._cfg.value)
            pos = 0
            if self._cfg.option != "None":
                pos = int(self._cfg.option)
            self.value.current(pos)

        elif element in [ttk.Spinbox]:
            to_ = 4
            if self._cfg.option != "None":
                to_ = int(self._cfg.option)
            self.value.config(from_=0,to=to_,wrap=True)

        elif element in [ttk.Spinbox]:
            to_ = 4
            if self._cfg.option != "None":
                to_ = int(self._cfg.option)
            self.value.config(from_=0,to=to_,wrap=True)

        elif element in [ttk.Checkbutton]:
            self.value.set(int(self._cfg.value))
        print(element)
        # self.


class SectionView(ttk.Frame):
    def __init__(self, master, sett:ConfigSetting,**kwargs):
        super().__init__(master, **kwargs)
        for k,section in Config.sections.items():
            for l,sett in section.members.items():
                v = SettingView(self,sett)



    def make_section_line(self):
        pass

class ConfigView(ttk.Frame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.left_pane = ttk.Frame(self)
        self.right_pane = ttk.Frame(self)

        self.left_pane.grid(column=1, row=1,sticky='news')
        self.right_pane.grid(column=2, row=1,sticky='news')
        self.rowconfigure(0,weight=1,minsize=50)
        self.rowconfigure(1,weight=2)
        self.rowconfigure(2,weight=1,minsize=50)

        self.columnconfigure(0,weight=1,minsize=350)
        self.columnconfigure(1,weight=1,minsize=200)
        self.columnconfigure(2,weight=1,minsize=800)
        self.columnconfigure(3,weight=1,minsize=350)


        self.make_menu_buttons(Config.sections_list)

    def make_menu_buttons(self,names:list):
        for i,b in enumerate(names):
            if b != "inner":
                btn = ttk.Button(self.left_pane,text=b,style="ConfigSection.TButton"
                                 , image=ImgCache.get_image(b), compound='left'
                                 , command=lambda :self._on_menu_button_press(b))
                btn.pack(fill='both',padx=5,pady=5)

    def _on_menu_button_press(self,name:str):
        for w in self.right_pane.winfo_children():
            w.destroy()
        conf:ConfigSection = Config.sections[name]
        cnt = 0
        for k,sett in conf.members.items():
            st = SettingView(self.right_pane,sett)
            st.pack()



