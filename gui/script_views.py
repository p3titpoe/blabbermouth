import tkinter as tk
from tkinter import ttk
from logic.signaling import emit,subscribe
from logic import db_models as models
from logic.helpers import ScriptUpdaterObject
from .helpers import ScriptLineTk, CharaterLineTk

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

class RoleControl(ttk.Frame):
    def __init__(self,master,sc:models.TransformedScriptModel,**kwargs):
        super().__init__(master,**kwargs)

        self.lbl_title = ttk.Label(self,text="Role Control")
        self.lbl_title.grid(column=0, row=0,sticky='ns')
        self.sep = ttk.Separator(self,orient="horizontal")
        self.sep.grid(column=0,row=1, columnspan=3)

        self.make_controls(sc)

    def make_controls(self,sc:models.TransformedScriptModel):
        print(sc.chars)


class ScriptView(ttk.Frame):
    def __init__(self, master, sc,clones,**kwargs):
        super().__init__(master, **kwargs)
        self.configure(padding=[5,0])
        self.canva = tk.Canvas(self)
        self.rolectr = RoleControl(self, sc)
        self.sb = ttk.Scrollbar(self,command=self.canva.yview )
        self.script = ttk.Frame(master=self.canva,name="lsiting")
        self.script.bind(
            "<Configure>",
            lambda e: self.canva.configure(scrollregion=self.canva.bbox("all"))
        )
        self.canva.create_window(0,0,anchor="nw", window=self.script)

        self.make_listing(sc)
        subscribe('scriptview-tmpr-list','script-inner-voice-switch',self.new_temper_list)

    def make_listing(self,sc):
        for w in self.script.winfo_children():
            w.destroy()

        sc_export = sc.script.listing
        sc_voices = [k for k in models.Clones.clones]
        cnt = 1
        for k,v in sc.script.listing.items():

                item_gui = ScriptLineTk(self.script,cb_list=sc_voices)
                item:models.ScriptLineModel = v
                item_gui.listnr = item.linenr
                item_gui.role.config(text=item.char)
                item_gui.speech.insert(tk.END,item.speech)

                #get + set the selected voicemodel id
                vx_idx = sc_voices.index(sc.chars[item.char])
                item_gui.voice.current(vx_idx)

                #get + set the selected temper id
                tmprs = models.Clones.temper_by_name(sc_voices[vx_idx])
                # print(tmprs, sc.chars[item.char])
                item_gui.temper.configure(values=tmprs)
                t_idx = 0
                if item.temper in tmprs:
                    t_idx = tmprs.index(item.temper)
                item_gui.temper.current(t_idx)
                # print(item_gui.listnr)
                item_gui.grid(column=0,row=k, pady=5, padx=5,sticky='nswe',)
                # item_gui.btn_rndr.configure(command=self.render)
                item_gui.btn_rndr.bind('<Button-1>', self.render)
                self.script.rowconfigure(k - 1, weight=1)

        self.canva.config(bg='#33393b',yscrollcommand=self.sb.set)
        # script.pack()
        # self.canva.pack(padx=5, pady=5, side='left',fill='both', expand=True)
        # self.sb.pack(side='left', fill="y")
        # self.rolectr.pack(side='left', fill='both')
        self.canva.grid(column=0,row=0,sticky='nswe')
        self.sb.grid(column=1, row=0,sticky='ns')
        self.rolectr.grid(column=2, row=0,sticky='nswe')

        self.grid_columnconfigure(0,weight=2,minsize=1250)
        self.grid_columnconfigure(1,weight=1)
        self.grid_columnconfigure(2,weight=1,minsize=150)
        self.grid_rowconfigure(0,weight=1,minsize=600)


    def new_temper_list(self,clonename:str):
        sco = ScriptUpdaterObject(data=models.Clones.temper_by_name(clonename),voice=clonename)
        emit('script-update-tempers',tmprs=sco)

    def render(self,event):
        w:ScriptLineTk = event.widget.grid_info()['in']
        print(w.listnr)

    def update_line(self,nmbr:int):
        pass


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



