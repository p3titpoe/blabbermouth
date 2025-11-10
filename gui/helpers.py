import tkinter as tk
from tkinter import ttk
from logic.helpers import ScriptUpdaterObject
from logic import signaling as sig


class ScriptLineTk(ttk.Frame):
    def __init__(self, master,cb_list:list = None, **kwargs):
        super().__init__(master, **kwargs)
        self._listnr = 0
        self.config(borderwidth=2,relief="raised",width=1200,padding=5)
        ##### ROW
        self.lbl_voice = ttk.Label(self,text="Voice Model :")
        self.lbl_tmpr = ttk.Label(self,text="Voice Temper")
        ##### ROW
        self.lbl_role = ttk.Label(self,text="Role :")
        self.role = ttk.Combobox(self)
        self.role.state((['readonly']))

        self.voice = ttk.Combobox(self)
        self.voice.state(["readonly"])
        if cb_list is not None:
            self.voice.configure(values=cb_list)
        self.voice.bind('<<ComboboxSelected>>',self.switch_scriptline_voice)

        self.temper = ttk.Combobox(self)
        self.temper.state(["readonly"])
        self.lbl_tmpr = ttk.Label(self,text="")
        ##### ROW
        self.speech = tk.Text(self, height=7)
        ##### ROW
        self.btns = ttk.Frame(self)
        self.btn_rndr = ttk.Button(self.btns,text="Render")
        self.btn_save = ttk.Button(self.btns,text="Save")
        self.btn_save.grid(column=0, row=0, sticky='e')
        self.btn_rndr.grid(column=1, row=0, sticky='e')

        ##### GRID LAYOUT
        self.lbl_voice.grid(column=2, row=0, sticky='nw')
        self.lbl_tmpr.grid(column=3, row=0, sticky='nw')
        self.lbl_role.grid(column=0,row=1,sticky='nw')
        self.role.grid(column=1, row=1,sticky='nw')
        self.voice.grid(column=2, row=1,sticky='nswe')
        self.temper.grid(column=3,row=1,sticky='nswe')
        self.lbl_tmpr.grid(column=4, row=1, sticky='ne')
        self.speech.grid(column=0, row=2, columnspan=5,sticky='we')
        self.btns.grid(column=4,row=3,sticky='e')
        ##### GRID CONFIG
        self.rowconfigure(0,weight=1)
        self.rowconfigure(1,weight=1)
        self.rowconfigure(2,weight=2)
        self.rowconfigure(3,weight=2,minsize=10)
        self.columnconfigure(0, weight=1, minsize=50)
        self.columnconfigure(1, weight=1, minsize=510)
        self.columnconfigure(2, weight=1, minsize=50)
        self.columnconfigure(3, weight=1, minsize=50)
        self.columnconfigure(4, weight=1, minsize=510)
        # self.columnconfigure(2, weight=2, minsize=200)

    @property
    def listnr(self) -> int:
        return self._listnr

    @listnr.setter
    def listnr(self, value: int):
        self._listnr = value
        sig.subscribe(f'scriptline-{self.listnr}-tempers', 'script-update-tempers', self.update_tempers)
        sig.subscribe(f'scriptline-{self.listnr}-voices', 'script-update-voices', self.update_voices)

    def switch_scriptline_voice(self,event):
        new_voice = self.voice.get()
        sig.emit('script-inner-voice-switch',clonename=new_voice)


    def update_tempers(self,tmprs:ScriptUpdaterObject):
        if tmprs.voice == self.voice.get():
            ol_tempr = self.temper.get()
            print(ol_tempr)
            ol_id = 0
            if  ol_tempr in tmprs.data:
                ol_id = tmprs.data.index(ol_tempr)
            self.temper.configure(values=tmprs.data)
            self.temper.current(ol_id)

    def update_voices(self, voices:ScriptUpdaterObject):
            ol_v = self.voice.get()
            ol_id = 0
            if ol_v in voices.data:
                ol_id = voices.data.index(ol_v)
            self.voice.configure(values=voices.data)
            self.voice.current(ol_id)

    def switch_scriptline_roles(self,event):
        new_role = self.role.get()



class RoleLineTk(ttk.Frame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.config(borderwidth=2, relief="raised",padding=5)

        ##### ROW
        self.lbl_role = ttk.Label(self,text="Role :")
        self.lbl_role.grid(column=1,row=0,sticky='ns')
        self.lbl_voice = ttk.Label(self,text="VoiceClone :")
        self.lbl_voice.grid(column=2,row=0,sticky='ns')

        ##### ROW
        self.role = ttk.Entry(self,state='readonly')
        self.role.grid(column=0,row=1,sticky='we')
        self.voice = ttk.Entry(self,state='readonly')
        self.voice.grid(column=2,row=1,sticky='we')

        ##### ROW
        self.btns = ttk.Frame(self)
        btns_w = 5
        self.btn_rename_role = ttk.Button(self.btns,width=btns_w)
        self.btn_rename_role.grid(column=0,row=1)
        self.btn_switch_voice = ttk.Button(self.btns,width=btns_w)
        self.btn_switch_voice.grid(column=1,row=1)
        self.btn_del_role = ttk.Button(self.btns,width=btns_w)
        self.btn_del_role.grid(column=2,row=1)

        self.btns.grid(column=0, row=3, columnspan=3, sticky='w')

        ###### GRID CONFIG
        self.grid_rowconfigure(0,weight=1)
        self.grid_rowconfigure(1,weight=1)
        self.grid_rowconfigure(2,weight=1,minsize=10)
        self.grid_rowconfigure(3,weight=1)
        self.grid_columnconfigure(0,weight=1,minsize=50)
        self.grid_columnconfigure(1,weight=1,minsize=30)
        self.grid_columnconfigure(2,weight=1,minsize=50)
        # self.grid_columnconfigure(3,weight=1,minsize=30)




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
