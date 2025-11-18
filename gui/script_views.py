import tkinter as tk
from tkinter import ttk
from tkinter.messagebox import askyesno,showinfo

from sympy.polys.matrices.dense import ddm_iinv

from .main_menu import ConetxtMenu
from logic.signaling import emit,subscribe,unsubscribe,subscribers,signals
from logic import db_models as models
from logic.helpers import ScriptUpdaterObject,SignalBusMsg
from .helpers import ScriptLineTk, CharaterLineTk
from .roles_view import RoleLineTk,RoleControl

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

class ScriptView(ttk.Frame):
    def __init__(self, master, sc,clones,**kwargs):
        super().__init__(master, **kwargs)
        self.configure(padding=[5,0])
        self._ts:models.TransformedScriptModel = sc
        self.canva = tk.Canvas(self)
        self.rolectr = RoleControl(self, sc,name="rolectrl")
        self.rolectr.bind("<Button-3>",self.contxt_menu)

        self.sb = ttk.Scrollbar(self,command=self.canva.yview )
        self.script = ttk.Frame(master=self.canva,name="script")
        self.script.bind(
            "<Configure>",
            lambda e: self.canva.configure(scrollregion=self.canva.bbox("all"))
        )
        self.script.bind("<Button-3>",self.contxt_menu)
        self.canva.create_window(0,0,anchor="nw", window=self.script)

        self.make_listing(sc)
        # self.bind("<Destroy>",self.on_destroy)

        subscribe('scriptview-tmpr-list','script-inner-voice-switch',self.new_temper_list)

    def contxt_menu(self,event):
        www:ttk.Frame = self.winfo_containing(event.x_root,event.y_root)
        cm =ConetxtMenu(self,www.winfo_name())
        cm.post(event.x_root, event.y_root)

    def chk_sub(self):
         reglist = [x for x in subscribers.registry_by_name.keys()]
         subs = f"Scriptview-{self._ts.sid}"
         if subs in reglist:
            pass
         else:
            subscribe(subs,'script-event-bus',self._dispatch)

    def make_listing(self,sc:models.TransformedScriptModel):
        self._tsc = sc
        self.script_clear(data=[])

        sc_voices = [k for k in models.Clones.clones]
        cnt = 1
        for k,v in self._tsc.script.listing.items():

                item_gui = ScriptLineTk(self.script,cb_list=sc_voices)
                item_gui.bind("<Button-3>",self.contxt_menu)
                item:models.ScriptLineModel = v
                item_gui.set_listnr(item.linenr)
                item_gui.role.configure(values=self._tsc.chars.roles)
                r_idx = self._tsc.chars.roles.index(item.char)
                item_gui.role.current(r_idx)
                item_gui.speech.insert(tk.END,item.speech)

                #get + set the selected voicemodel id
                vx_idx = sc_voices.index(self._tsc.chars.chars[item.char])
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
                item_gui.grid(column=0,row=k, pady=5, padx=5,sticky='nswe')
                # item_gui.btn_rndr.configure(command=self.render)
                item_gui._old_role = item_gui.role.get()
                item_gui.btn_rndr.bind('<Button-1>', self.render)
                self.script.rowconfigure(k - 1, weight=1)

        self.canva.config(bg='#33393b',yscrollcommand=self.sb.set)
        # self.
        # script.pack()
        # self.canva.pack(padx=5, pady=5, side='left',fill='both', expand=True)
        # self.sb.pack(side='left', fill="y")
        # self.rolectr.pack(side='left', fill='both')
        self.canva.grid(column=0,row=0,sticky='nswe')
        self.sb.grid(column=1, row=0,sticky='ns')
        self.rolectr.grid(column=2, row=0,sticky='nswe')

        self.grid_columnconfigure(0,weight=2,minsize=1450)
        self.grid_columnconfigure(1,weight=0)
        self.grid_columnconfigure(2,weight=1)
        self.grid_rowconfigure(0,weight=1,minsize=600)

        self.chk_sub()


    def on_destroy(self,event):
        unsubscribe(f"Scriptview-{self._ts.sid}")
        unsubscribe('scriptview-tmpr-list')


    def _dispatch(self,msg:SignalBusMsg):
        skel = {'line_add': self.line_add,
                'line_delete': self.line_delete,
                'script_save':self.script_save,
                'script_export':self.script_export,
                'script_clear':self.script_clear,
                'script_reload':self.script_reload,
                'role_add':self.role_add,
                'line-role-switch':self.line_role_switch}
        if msg.event_name in skel:
            skel[msg.event_name](data=msg.data)
        # print(obj,func)

    def line_add(self,data:list):
        scriptlib = self._ts.script
        sc_voices = [k for k in models.Clones.clones]
        item = models.ScriptLineModel()
        item.speech = 'Write here..'
        item.char = self._ts.chars.roles[0]
        k = [x for x in self._tsc.script.listing.keys()]
        k = sorted(k,reverse=True)[0]
        item.linenr = k+1

        item_gui: ScriptLineTk = ScriptLineTk(self.script,cb_list=sc_voices)
        if len(data) == 1 and isinstance(data[0],dict):
            item = data[0]['db']
            k = data[0]['k']

        item_gui.bind("<Button-3>", self.contxt_menu)
        # item_gui.listnr = item.linenr
        item_gui.role.configure(values=self._tsc.chars.roles)
        r_idx = self._tsc.chars.roles.index(item.char)
        item_gui.role.current(r_idx)
        item_gui.speech.insert(tk.END, item.speech)

        # get + set the selected voicemodel id
        vx_idx = sc_voices.index(self._tsc.chars.chars[item.char])
        item_gui.voice.current(vx_idx)

        # get + set the selected temper id
        tmprs = models.Clones.temper_by_name(sc_voices[vx_idx])
        # print(tmprs, sc.chars[item.char])
        item_gui.temper.configure(values=tmprs)
        t_idx = 0
        if item.temper in tmprs:
            t_idx = tmprs.index(item.temper)
        item_gui.temper.current(t_idx)
        # print(item_gui.listnr)
        item_gui.grid(column=0, row=k, pady=5, padx=5, sticky='nswe')
        # item_gui.btn_rndr.configure(command=self.render)
        item_gui._old_role = item_gui.role.get()
        item_gui.btn_rndr.bind('<Button-1>', self.render)
        self.script.rowconfigure(k - 1, weight=1)



        # scriptlib.add()

    def line_delete(self,data:list):
        # print(data)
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

    def script_save(self,data:list):
        for w in self.script.winfo_children():
            print(w.winfo_name())
        # self._ts.save()
        showinfo('Save successful!',f"Script {self._ts.label} has been saved.")

    def script_export(self,data:list):
        print(data)

    def script_clear(self,data:list):
        for w in self.script.winfo_children():
            w.destroy()

    def script_reload(self,data:list):
        self.make_listing(self._ts)

    def role_add(self,data:list):
        print(data)

    def line_role_switch(self,data:list):
        print(data)
        listnr = data[1]
        new_role_voice = self._ts.chars.chars[data[0]]
        print(new_role_voice)
        newe_voice_id = models.Clones.clones_list.index(new_role_voice)
        tmprs = models.Clones.temper_by_name(new_role_voice)
        msg = SignalBusMsg(event_name='internal-role-switch',data=[newe_voice_id,tmprs,listnr])
        print(msg)
        emit('script-event-bus',msg=msg)
        # emit('script-update-voices',voices=ScriptUpdaterObject(data=))

    def new_temper_list(self,clonename:str):
        sco = ScriptUpdaterObject(data=models.Clones.temper_by_name(clonename),voice=clonename)
        emit('script-update-tempers',tmprs=sco)

    def render(self,event):
        w:ScriptLineTk = event.widget.grid_info()['in']
        print(w)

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



