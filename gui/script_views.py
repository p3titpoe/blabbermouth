import tkinter as tk
from tkinter import ttk
from tkinter.messagebox import askyesno,showinfo
from .dialogs import AskList,RenderProgress
from .main_menu import ConetxtMenu
from logic.signaling import emit,subscribe,unsubscribe,subscribers,signals
from logic import db_models as models
from logic.config import Config
from logic.helpers import ScriptUpdaterObject,SignalBusMsg
from .helpers import ScriptLineTk
from .roles_view import RoleLineTk,RoleControl


class ScriptView(ttk.Frame):
    def __init__(self, master,**kwargs):
        super().__init__(master, **kwargs)
        self.configure(padding=[5,0])
        self._ts:models.TransformedScriptModel = models.TransformedScriptModel()
        self.canva = tk.Canvas(self)
        self.rolectr = RoleControl(self, self._ts,name="rolectrl")
        self.rolectr.bind("<Button-3>",self.contxt_menu)

        self.sb = ttk.Scrollbar(self,command=self.canva.yview )
        self.script = ttk.Frame(master=self.canva,name="script")
        self.script.bind(
            "<Configure>",
            lambda e: self.canva.configure(scrollregion=self.canva.bbox("all"))
        )
        self.script.bind("<Button-3>",self.contxt_menu)
        self.canva.create_window(0,0,anchor="nw", window=self.script)

        self.make_listing()

        subscribe('scriptview-tmpr-list','script-inner-voice-switch',self.new_temper_list)
        subscribe('ScriptView', 'system-event-bus', self._dispatch)

    def _dispatch(self,msg:SignalBusMsg):
        print("SCRIPTVIEW DIS ", msg)

        skel = {'line_add': self.line_add,
                'line_delete': self.line_delete,
                'line-role-switch': self.line_role_switch,
                'script_save':self.script_save,
                'script_export':self.script_export,
                'script_clear':self.script_clear,
                'script_reload':self.script_reload,
                'script_render': self.script_render,
                'script_switch':self.script_switch,
                'role_add':self.role_add,
                'role_render': self.role_render
                }
        if msg.event_name in skel:
            skel[msg.event_name](data=msg.data)

    def contxt_menu(self,event):
        www:ttk.Frame = self.winfo_containing(event.x_root,event.y_root)
        cm =ConetxtMenu(self,www.winfo_name())
        cm.post(event.x_root, event.y_root)

    def chk_sub(self):
         reglist = [x for x in subscribers.registry_by_name.keys()]
         subs = f"Scriptview"
         if subs in reglist:
            pass
         else:
            subscribe(subs,'script-event-bus',self._dispatch)

    def make_listing(self):
        self.script_clear(data=[])
        for k,v in self._ts.script.listing.items():
                dd = {'db':v,'k':k}

                self.line_add([dd])

        self.canva.config(bg='#33393b',yscrollcommand=self.sb.set)
        self.canva.grid(column=0,row=0,sticky='nswe')
        self.sb.grid(column=1, row=0,sticky='ns')
        self.rolectr.grid(column=2, row=0,sticky='nswe')

        self.grid_columnconfigure(0,weight=2,minsize=1450)
        self.grid_columnconfigure(1,weight=0)
        self.grid_columnconfigure(2,weight=1)
        self.grid_rowconfigure(0,weight=1,minsize=600)

        self.chk_sub()

    def on_destroy(self,event):
        unsubscribe(f"Scriptview")
        unsubscribe('scriptview-tmpr-list')

    def line_add(self,data:list):
        sc_voices = [k for k in models.Clones.clones]
        item = models.ScriptLineModel()
        item.speech = 'Write here..'
        item.char = self._ts.chars.roles[0]
        k = [x for x in self._ts.script.listing.keys()]
        k = sorted(k,reverse=True)[0]
        item.linenr = k+1

        item_gui: ScriptLineTk = ScriptLineTk(self.script,cb_list=sc_voices)
        if len(data) == 1 and isinstance(data[0],dict):
            item = data[0]['db']
            k = data[0]['k']

        item_gui.bind("<Button-3>", self.contxt_menu)
        item_gui.set_listnr(item.linenr)
        item_gui.role.configure(values=self._ts.chars.roles)
        r_idx = self._ts.chars.roles.index(item.char)
        item_gui.role.current(r_idx)
        item_gui.speech.insert(tk.END, item.speech)

        # get + set the selected voicemodel id
        vx_idx=0
        if self._ts.chars.chars[item.char] != '':
            vx_idx = sc_voices.index(self._ts.chars.chars[item.char])
        item_gui.voice.current(vx_idx)

        # get + set the selected temper id
        tmprs = models.Clones.temper_by_name(sc_voices[vx_idx])
        item_gui.temper.configure(values=tmprs)
        t_idx = 0
        if item.temper in tmprs:
            t_idx = tmprs.index(item.temper)
        item_gui.temper.current(t_idx)
        item_gui.grid(column=0, row=k, pady=5, padx=5, sticky='nswe')
        # item_gui.btn_rndr.configure(command=self.render)
        item_gui._old_role = item_gui.role.get()
        # item_gui.btn_rndr.bind('<Button-1>', self.render)
        self.script.rowconfigure(k - 1, weight=1)

    def line_delete(self,data:list):
        lines = {w._listnr:w for w in self.script.winfo_children()}
        if isinstance(data[0],str):
            nr:str = data[0][-1]
            out = 0
            if nr.isalpha():
                out = 1
            else:
                out = int(nr)
        elif isinstance(data[0],int):
            out = data[0]

        dlg = askyesno("Line Delete",f"Do you really want to delete line {out}")
        if dlg:
            w = lines[out]
            w.destroy()
            self._ts.script.remove(out)

    def script_save(self,data:list):
        silent = False
        if len(data)==1 and isinstance(data[0],bool):
            silent = data[0]
        for w in self.script.winfo_children():
            dd:models.ScriptLineModel = w.collect_to_Scripline()
            self._ts.script.update(dd.linenr,dd)
        msg = f"Script {self._ts.label} has been saved."
        if not self._ts.save():
            msg = (f"Script {self._ts.label} has not been saved."
                   f"\nPlease check the log")

        if not silent:
            showinfo('Info',msg)

    def script_export(self,data:list):
        print(data)

    def script_clear(self,data:list):
        for w in self.script.winfo_children():
            w.destroy()

    def script_reload(self,data:list):
        self.make_listing()

    def script_switch(self,data:list):
        self._ts.switch_script(data[0])
        self.script_clear(data)
        self.script_reload(data)
        self.rolectr.reload_controls(self._ts)
        Config.inner_settings.by_name('last_script').value = data[0]
        hist = Config.inner_settings.by_name('script_history').value
        tmp = [x for x in hist if x != data[0]]
        data.extend(tmp)
        Config.inner_settings.by_name('script_history').value = data
        Config.inner_settings.save_settings()
        emit('menu-event-bus',msg=SignalBusMsg(event_name="recent_files_refresh",data=[]))

    def role_add(self,data:list):
        print(data)

    def line_role_switch(self,data:list):
        listnr = data[1]
        new_role_voice = self._ts.chars.chars[data[0]]
        newe_voice_id = models.Clones.clones_list.index(new_role_voice)
        tmprs = models.Clones.temper_by_name(new_role_voice)
        msg = SignalBusMsg(event_name='internal-role-switch',data=[newe_voice_id,tmprs,listnr])
        emit('script-event-bus',msg=msg)

    def new_temper_list(self,clonename:str):
        sco = ScriptUpdaterObject(data=models.Clones.temper_by_name(clonename),
                                  event_name="update_tempers",
                                  voice=clonename)
        emit('srciptline-event-bus',msg=sco)

    def script_render(self,data:list):
        rlist = []
        for w in self.script.winfo_children():
            rndr = w.collect_to_Renderobject()
            rlist.append(rndr)
        rndr = RenderProgress(self,'Render',SignalBusMsg(event_name='list',data=[rlist]))

        # emit('render-bus',msg=SignalBusMsg(event_name='list',data=[rlist]))

    def role_render(self,data:list):
        msg = AskList(self,msg="Chose Role:",opts=self._ts.chars.roles)
        if msg.result != None:
            rlist = []
            for w in self.script.winfo_children():
                print(data)
                if w.role.get() == msg.result:
                    rlist.append(w.collect_to_Renderobject())
            smsg = SignalBusMsg(event_name='list', data=[rlist])
            smsg.msg_option = {'role':msg.result}
            rndr = RenderProgress(self,'Render',smsg)
            emit('render-bus',msg=smsg)


    def update_line(self,nmbr:int):
        pass



