import tkinter as tk
from tkinter import ttk
from tkinter.messagebox import showinfo
from tkinter.simpledialog import askstring
from tkinter.filedialog import askdirectory
from pathlib import Path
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

        name = self._cfg.name.replace("_"," ")
        name = name.capitalize()
        self.name = ttk.Label(self,text=name,width=25)
        el_type = type(self._cfg.value)
        element = trans_lib[self._cfg.oftype]
        self.value = element(self)
        self._make_value_entry(element)
        self.name.grid(column=0,row=0,sticky="ew")
        self.value.grid(column=1,row=0,sticky="ew")

        self.rowconfigure(0,weight=1)
        self.columnconfigure(0,weight=1,minsize=30)
        self.columnconfigure(1,weight=1,minsize=30)
        self.columnconfigure(2,weight=1,minsize=30)


    def _make_value_entry(self,element):

        if element in [ttk.Entry]:
            self.value.insert(tk.END,self._cfg.value)
            if self._cfg.section == 'paths':
                btn = ttk.Button(self,image=ImgCache.get_image('file_search'),style="ConfigSection.TButton",compound='left',command=self._opendir)
                btn.grid(column=2, row=0,sticky='news')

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

        elif element in [ttk.Checkbutton]:
            if self._cfg.value:
                self.value.state(['selected'])
            # self.value.set(int(self._cfg.value))

        self.value.bind('<FocusOut>',self._update_val)

    def _update_val(self,event):
        if not isinstance(event.widget,ttk.Checkbutton):
            if self.value.get() != self._cfg.value:
                self._cfg.value = self.value.get()
        elif isinstance(event.widget,ttk.Checkbutton):
            res = False
            ll = self.value.state()
            if 'selected' in ll:
                res = True
            self._cfg.value = res


    def _opendir(self):
        fdlg = askdirectory(initialdir='~/Desktop',title='Select directory')
        if isinstance(fdlg,str):
            fdlg_p = Path(fdlg)
            if fdlg_p.exists():
                self.value.delete(0,tk.END)
                self.value.insert(tk.END,fdlg)
        else:
            showinfo('Info',f'Path {fdlg} seems wrong.')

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
        self.left_pane = ttk.Frame(self,height=600,width=100)
        self.sepv = ttk.Separator(self,orient='vertical')
        self.right_pane = ttk.Frame(self,height=600,width=250)

        self.left_pane.grid(column=1, row=1,sticky='news')
        self.sepv.grid(column=2,row=1,sticky="ns")
        self.right_pane.grid(column=3, row=1,sticky='news',padx=10)
        self.rowconfigure(0,weight=1,minsize=10)
        self.rowconfigure(1,weight=2,minsize=600)
        self.rowconfigure(2,weight=1,minsize=50)

        self.columnconfigure(0,weight=1,minsize=350)
        self.columnconfigure(1,weight=1,minsize=100)
        self.columnconfigure(2,weight=0)
        self.columnconfigure(3,weight=1,minsize=550)
        self.columnconfigure(4,weight=1,minsize=350)


        self.make_menu_buttons(Config.sections_list)

    def make_menu_buttons(self,names:list):
        for i,b in enumerate(names):
            if b != "inner":
                btn = ttk.Button(self.left_pane,text=b,style="ConfigSection.TButton"
                                 , image=ImgCache.get_image(b), compound='left')
                                 # , command=lambda :self._on_menu_button_press(b))
                btn.bind('<Button-1>', self._on_menu_button_press)

                # btn.grid(column=0,row=i,padx=5,pady=5,sticky='we')
                btn.pack(fill='x',pady=5,padx=5,anchor="n")
                # self.left_pane.rowconfigure(i,weight=1)


        self.left_pane.columnconfigure(0,weight=1,minsize=150)

    def _on_menu_button_press(self,event):
        name = event.widget['text']
        for w in self.right_pane.winfo_children():
            w.destroy()
        conf:ConfigSection = Config.sections[name]
        cnt = 2
        self.sett_title_lbl = ttk.Label(self.right_pane,text=name)
        self.sett_title_lbl.grid(column=0,row=0,pady=5,sticky="news")
        sep = ttk.Separator(self.right_pane,orient='horizontal')
        sep.grid(column=0, row=1,sticky="we")
        for k,sett in conf.members.items():
            st = SettingView(self.right_pane,sett)
            # st.pack(fill='y',pady=5)
            st.grid(column=0,row=cnt,pady=5)
            cnt += 1
        ll = ttk.Button(self.right_pane,image=ImgCache.get_image('save'),command=lambda :Config.save_section(name))
        # ll.pack(fill="x",pady=5,padx=30)
        ll.grid(column=0,row=cnt+1,pady=5,sticky="e")

        self.right_pane.columnconfigure(0,weight=1,minsize=300)



