import tkinter as tk
from tkinter import ttk
from tkinter.simpledialog import askstring
from logic.helpers import ScriptUpdaterObject,icon_set,ImgCache,SignalBusMsg
from logic import signaling as sig
from logic.db_models import ScriptLineModel



class ScriptLineTk(ttk.Frame):
    def __init__(self, master,cb_list:list = None, **kwargs):
        super().__init__(master, **kwargs)
        self._listnr = 0
        self._old_role = ""
        self.config(borderwidth=2,relief="raised",width=1200,padding=5)
        ##### ROW
        self.lbl_voice = ttk.Label(self,image=ImgCache.get_image('voices'),width=10)
        self.lbl_tmpr = ttk.Label(self,image=ImgCache.get_image('tempers'),width=10)
        ##### ROW
        self.lbl_role = ttk.Label(self,image=ImgCache.get_image('roles'))
        self.role = ttk.Combobox(self)
        self.role.state((['readonly']))
        self.role.bind('<<ComboboxSelected>>',self._on_combosel)

        self.voice = ttk.Combobox(self)
        self.voice.state(["readonly"])
        if cb_list is not None:
            self.voice.configure(values=cb_list)
        self.voice.bind('<<ComboboxSelected>>',self.switch_scriptline_voice)

        self.temper = ttk.Combobox(self)
        self.temper.state(["readonly"])
        # self.temper.bind('<<ComboboxSelected>>',self._on_combosel)

        self.lbl_tmpr2 = ttk.Label(self,text="")
        ##### ROW
        self.speech = tk.Text(self, height=7)
        ##### ROW
        self.btns = ttk.Frame(self)
        # rndr_i = rndr_img.subsample(3,3)
        self.btn_rndr = ttk.Button(self.btns,image=ImgCache.get_image('render'))
        self.btn_save = ttk.Button(self.btns,image=ImgCache.get_image('save'),command=self._on_save_button)
        self.btn_delete = ttk.Button(self.btns,image=ImgCache.get_image('line_delete'),command=lambda : sig.emit('script-event-bus',msg = SignalBusMsg('line_delete',[self._listnr])))
        self.btn_rndr.grid(column=0, row=0, sticky='e')
        self.btn_save.grid(column=1, row=0, sticky='e')
        self.btn_delete.grid(column=2, row=0, sticky='e')


        ##### GRID LAYOUT
        self.lbl_voice.grid(column=2, row=0, sticky='we')
        self.lbl_tmpr.grid(column=3, row=0, sticky='news')
        self.lbl_role.grid(column=0,row=1,sticky='nw')
        self.role.grid(column=1, row=1,sticky='nw')
        self.voice.grid(column=2, row=1,sticky='nswe')
        self.temper.grid(column=3,row=1,sticky='nswe')
        # self.lbl_tmpr.grid(column=4, row=1, sticky='nswe')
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
        self.bind('<Destroy>',self._on_destroy)

    @property
    def listnr(self) -> int:
        return self._listnr

    def set_listnr(self, value: int):
        self._listnr = value
        self._make_subs()

    def _make_subs(self):
        sig.subscribe(f'scriptline-{self.listnr}-tempers', 'script-update-tempers', self.update_tempers)
        sig.subscribe(f'scriptline-{self.listnr}-voices', 'script-update-voices', self.update_voices)
        sig.subscribe(f'scriptline-{self.listnr}-roles', 'script-update-roles', self.update_roles)
        sig.subscribe(f'scriptline-{self.listnr}-roles-sw', 'role-voice-switch', self.voice_switch)
        sig.subscribe(f'scriptline-{self.listnr}-roles-i','script-event-bus',self._on_internal_role_switch)

    def _on_save_button(self):
        scl = self.collect_to_Scripline()
        self.master.master.master._ts.script.update(self._listnr,scl)
        sig.emit('script-event-bus',msg = SignalBusMsg(event_name='script_save',data=[True]))

    def collect_to_Scripline(self) -> ScriptLineModel:
        scl = ScriptLineModel()
        scl.linenr = self._listnr
        scl.char = self.role.get()
        scl.temper = self.temper.get()
        scl.speech = self.speech.get("1.0", "end-1c")
        return scl

    def switch_scriptline_voice(self,event):
        new_voice = self.voice.get()
        sig.emit('script-inner-voice-switch',clonename=new_voice)
        self._on_combosel(event)

    def update_roles(self,roles:ScriptUpdaterObject):
        olidx = self.role.current()
        self.role.configure(values=roles.data)
        self.role.current(olidx)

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

    def voice_switch(self,sco:ScriptUpdaterObject):
        if sco.char == self.role.get():
            self.voice.current(sco.data[0])

    def switch_scriptline_roles(self,event):
        new_role = self.role.get()

    def rename_role(self,sco:ScriptUpdaterObject):
        if self.role['text'] == sco.char:
            self.role['text'] = sco.data[0]

    def _on_combosel(self,event):
        msg = SignalBusMsg(event_name='line-role-switch',data=[self.role.get(),self._listnr])
        self._old_role = self.role.get()
        sig.emit('script-event-bus',msg=msg)

    def _on_internal_role_switch(self,msg:SignalBusMsg):
        if msg.event_name == "internal-role-switch" and self.listnr == msg.data[2]:
            new_voice_id = msg.data[0]
            tmprs = msg.data[1]
            new_role_id = msg.data[2]
            self.role.current(new_role_id)
            self.voice.current(new_voice_id)
            self.temper.configure(values=tmprs)
            self.temper.current(0)

    def _on_destroy(self,event):
        sig.unsubscribe(f'scriptline-{self.listnr}-tempers')
        sig.unsubscribe(f'scriptline-{self.listnr}-voices')
        sig.unsubscribe(f'scriptline-{self.listnr}-roles')
        sig.unsubscribe(f'scriptline-{self.listnr}-roles-sw')
        sig.unsubscribe(f'scriptline-{self.listnr}-roles-i')
        self.destroy()


class RoleLineTk(ttk.Frame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.config(borderwidth=2, relief="raised",padding=5)

        ##### ROW
        self.lbl_role = ttk.Label(self,text="  Role:",image=ImgCache.get_image('roles'),compound='left')
        self.lbl_voice = ttk.Label(self,text="  Voice:", image=ImgCache.get_image('voices'),compound='left')

        ##### ROW
        self.role = ttk.Label(self,borderwidth=2,relief='sunken',width=20)
        self.voices = ttk.Combobox(self,state="readonly")
        self.voices.bind("<<ComboboxSelected>>",self.voice_switch)

        ##### ROW
        self.btns = ttk.Frame(self)
        btns_w = 5
        self.btn_rename_role = ttk.Button(self.btns,
                                          width=btns_w,
                                          image= ImgCache.get_image('rename'),
                                          command=lambda:self.rename_role(self.role['text']))

        self.btn_rename_role.grid(column=0,row=1)
        # self.btn_switch_voice = ttk.Button(self.btns,width=btns_w,text="V")
        # self.btn_switch_voice.grid(column=1,row=1)
        self.btn_del_role = ttk.Button(self.btns,width=btns_w,image=ImgCache.get_image('roles_delete'))
        self.btn_del_role.grid(column=1,row=1)

        ###### GRID Layout
        self.lbl_role.grid(column=0,row=0,sticky='nw')
        self.lbl_voice.grid(column=2,row=0,sticky='ns')
        self.role.grid(column=0,row=1,sticky='we')
        self.voices.grid(column=2,row=1,sticky='we')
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

    def rename_role(self,name:str):
        old_name = name
        new_name = askstring('Change Role Name',f'Rename {old_name}' )
        if new_name:
            if new_name != old_name:
                sco = ScriptUpdaterObject(data=[new_name],char=old_name)
                self.role['text'] = new_name
                sig.emit('role-rename',sco=sco )


    def voice_switch(self,event):
        sco = ScriptUpdaterObject(data=[self.voices.current()],char=self.role['text'])
        sig.emit('role-voice-switch',sco=sco)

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
