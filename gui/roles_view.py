import tkinter as tk
from tkinter import ttk
from logic.signaling import emit,subscribe
from logic import db_models as models
from logic.helpers import ScriptUpdaterObject
from .helpers import RoleLineTk

class RoleControl(ttk.Frame):
    def __init__(self,master,sc:models.TransformedScriptModel,**kwargs):
        super().__init__(master,**kwargs)
        self.roleslist = sc._chars
        print("******",sc)

        self.lbl_title = ttk.Label(self,text="Role Control")
        self.lbl_title.grid(column=0, row=0,sticky='ns')
        # self.sep = ttk.Separator(self,orient="horizontal")
        # self.sep.grid(column=0,row=1, sticky="we")
        self.rolectrl = ttk.Frame(self)
        self.make_controls(sc)
        self.rolectrl.grid(column=0,row=2,sticky="w")

        self.grid_columnconfigure(0,weight=1,minsize=10)
        # self.grid_columnconfigure(0,weight=1)
        # self.grid_columnconfigure(0,weight=1)



    def make_controls(self,sc:models.TransformedScriptModel):
        cnt=0
        for role,voice in sc.chars.chars.items():
            rl = RoleLineTk(self.rolectrl)
            rl.grid(column=0,row=cnt)
            cnt += 1
