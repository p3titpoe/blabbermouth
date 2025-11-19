import tkinter as tk
from tkinter import ttk
from logic import db_models as models
from tkinter.filedialog import FileDialog
from dataclasses import dataclass,field
from tkinter.simpledialog import askstring
from logic.helpers import ScriptUpdaterObject,ImgCache,icon_set
from logic import signaling as sig

def make_tempers_tab(master,voice)->ttk.Frame:
    win = ttk.Frame(master)
    lbl_tmprn = ttk.Label(win, text='Name')
    lbl_tmprn.grid(column=0, row=0,sticky='nw')
    lbl_cfg = ttk.Label(win, text="CFG")
    lbl_cfg.grid(column=1, row=0)
    lbl_exa = ttk.Label(win, text='EXA')
    lbl_exa.grid(column=2, row=0)
    lbl_tmp = ttk.Label(win, text='TMP')
    lbl_tmp.grid(column=3, row=0)

    for p,t in enumerate(voice.tempers.tempers):
        i = p+1
        tmr = voice.tempers.by_name(t)
        lbl_tmpr = ttk.Label(win,text=tmr.label)
        lbl_tmpr.grid(column=0, row=i,sticky='nw')

        nr_cfg = ttk.Label(win,text=str(tmr.cfg))
        nr_cfg.grid(column=1,row=i)
        nr_exa = ttk.Label(win,text=str(tmr.exa))
        nr_exa.grid(column=2,row=i)
        nr_tmp = ttk.Label(win,text=str(tmr.tmp))
        nr_tmp.grid(column=3,row=i)
    fakel = ttk.Label(win,text="")
    fakel.grid(column=0,row=len(voice.tempers.tempers)+2)

    win.columnconfigure(0,weight=1,minsize=80)
    win.columnconfigure(1,weight=1,minsize=80)
    win.columnconfigure(2,weight=1,minsize=80)
    win.columnconfigure(3,weight=1,minsize=80)
    return win

class CharaterLineTk(ttk.Frame):
    def __init__(self, master,char,voice, **kwargs):
        super().__init__(master, **kwargs)
        self.config(borderwidth=2,relief="raised")

        self.listnr = 0
        self.lbl_c = ttk.Label(self,text='ROLE :')
        self.lbl_c.grid(column=0, row=0,sticky='nw')
        self.lbl_char = ttk.Label(self,text=char, borderwidth=2)
        self.lbl_char.grid(column=1, row=0,sticky='nw')
        self.lbl_n = ttk.Label(self, text='MODEL :')
        self.lbl_n.grid(column=0, row=1,sticky='nw')
        self.lbl_voice =ttk.Label(self,text=voice.name)
        self.lbl_voice.grid(column=1,row=1,sticky='nw')
        self.tmpr_tab = make_tempers_tab(self,voice)
        self.tmpr_tab.grid(column=1,row=2, columnspan=3,sticky='nswe')


        self.columnconfigure(0,weight=1,minsize=50)
        self.columnconfigure(1,weight=1,minsize=250)
        # self.columnconfigure(2,weight=1,minsize=400)
        # self.columnconfigure(3,weight=1,minsize=400)
        self.rowconfigure(0,weight=1)
        self.rowconfigure(1,weight=1)
        self.rowconfigure(2,weight=3)

class CharView(ttk.Frame):
    def __init__(self, master,sc:models.TransformedScriptModel,charlib: models.Clonelib ,**kwargs):
        super().__init__(master, **kwargs)
        self.canva = tk.Canvas(self)
        self.sb = ttk.Scrollbar(self, command=self.canva.yview)
        self.characters = ttk.Frame(master=self.canva)
        self.characters.bind(
            "<Configure>",
            lambda e: self.canva.configure(scrollregion=self.canva.bbox("all"))
        )
        self.canva.create_window(0, 0, anchor="nw", window=self.characters)
        cnt=0
        for c,vc in sc.chars.items():
            cm = CharaterLineTk(self.characters,c,charlib.clones[vc])
            cm.grid(column=0,row=cnt,padx=5,pady=5,sticky='nswe')
            cnt += 1
        self.canva.config(bg='#33393b',yscrollcommand=self.sb.set)
        self.canva.pack(padx=5, pady=5, side='left',fill='both', expand=True)


class TextView(ttk.Frame):
    def __init__(self, master, txt, **kwargs):
        super().__init__(master, **kwargs)

        self.texted = tk.Text(self,width=800)
        self.texted.insert(tk.END,txt)
        self.texted.grid(column=0, row=0,sticky='nswe')
        self.btn_save = ttk.Button(self,text="Save",command=self.save)
        self.btn_save.grid(column=0,row=1, sticky='e')

        self.rowconfigure(0, weight=2,minsize=1000)
        self.rowconfigure(1, weight=1)
        self.columnconfigure(0, weight=1, minsize=100)

    def save(self):
        print("__________ TEXT SHOULD BE SAVED   _____________________")


