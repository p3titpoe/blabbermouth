import tkinter as tk
from tkinter import ttk
from logic.signaling import emit,subscribe
from logic import db_models as models
from logic.helpers import ScriptUpdaterObject,ImgCache
from .helpers import RoleLineTk
from .main_menu import ConetxtMenu

class RoleControl(ttk.Frame):
    def __init__(self,master,sc:models.TransformedScriptModel,**kwargs):
        super().__init__(master,**kwargs)
        self.roleslist = sc._chars
        # print("******",sc)

        self.lbl_title = ttk.Label(self,image=ImgCache.get_image('roles'),text="Role Control",compound='left')
        self.lbl_title.grid(column=0, row=0,sticky='ns')
        # self.sep = ttk.Separator(self,orient="horizontal")
        # self.sep.grid(column=0,row=1, sticky="we")
        self.rolectrl = ttk.Frame(self)
        self.make_controls(sc)
        self.rolectrl.grid(column=0,row=2,sticky="w")

        self.grid_columnconfigure(0,weight=1,minsize=10)
        subscribe(f'rolectrl-roles', 'roleline-event-bus', self.rename_role)

    def contxt_menu(self,event):
        # print(event)
        www:ttk.Frame = self.winfo_containing(event.x_root,event.y_root)
        print(www.winfo_name())
        cm =ConetxtMenu(self,www.winfo_name())
        cm.post(event.x_root, event.y_root)

    def rename_role(self,msg:ScriptUpdaterObject):
        if msg.event_name == 'role_rename':
            new_reg = {k if k != msg.char else msg.data[0] : v for k,v in self.roleslist.chars.items() }
            self.roleslist._reg = new_reg
            ssco = ScriptUpdaterObject(event_name='update_roles',data=self.roleslist.roles,char=msg.char)
            emit('srciptline-event-bus',msg=ssco)

    def make_controls(self,sc:models.TransformedScriptModel):
        cnt=0
        for role,voice in sc.chars.chars.items():
            rl = RoleLineTk(self.rolectrl)
            rl.listnr = cnt
            rl.bind("<Button-3>",self.contxt_menu)
            rl.role.configure(text=role)
            v_idx = 0
            if voice in models.Clones.clones_list:
                v_idx = models.Clones.clones_list.index(voice)
            rl.voices.configure(values=models.Clones.clones_list)
            rl.voices.current(v_idx)
            rl.voices.bind('<<ComboboxSelected>>',self.cmb_update)
            rl.grid(column=0,row=cnt)
            cnt += 1

    def cmb_update(self,event):
        print(f"ROLELINE-{event.widget.master.listnr} ")
        role = event.widget.master.role['text']
        vx = event.widget.get()
        vxid = event.widget.current()
        sco = ScriptUpdaterObject(event_name="switch_role_voice",data=[vxid],char=role)
        msg = ScriptUpdaterObject(event_name="update_tempers",data=models.Clones.temper_by_name(vx),voice=vx)
        self.roleslist.update(role,vx)
        print(msg)
        emit('srciptline-event-bus',msg=sco)
        emit('srciptline-event-bus',msg=msg)

    def reload_controls(self,sc:models.TransformedScriptModel):
        for w in self.rolectrl.winfo_children():
            w.destroy()
        self.make_controls(sc)