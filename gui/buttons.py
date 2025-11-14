import tkinter as tk
from tkinter import ttk
from dataclasses import dataclass,field
from tkinter.simpledialog import askstring
from logic.helpers import ScriptUpdaterObject,icon_set
from logic import signaling as sig


@dataclass
class ImgCache:
    _reg:dict = field(init=False,default_factory=dict)
    _path:str = "/home/petrit/Code/voice_generator/gui/iconfont/"

    @property
    def avaiable(self)->list[str]:
        return [x for x in self._reg]

    @property
    def lib(self)->dict:
        return self._reg

    def get_image(self,name:str)->tk.PhotoImage:
        out:tk.PhotoImage
        if name not in self.avaiable:
            out = self.load_img(name)
        else:
           out = self._reg[name]

        return out

    def load_img(self,name:str)->tk.PhotoImage:
        file = f"{self._path}{name}.png"
        rndr_img = tk.PhotoImage(file=file)
        if name not in self._reg:
            self._reg[name] = rndr_img
        return self._reg[name]


class ScriptLineButtons(ttk.Frame):
    def __init__(self,master,functions:dict, **kwargs):
        super().__init__(master,**kwargs)
        self.rndr_btn_img = icon_set('render')
        self.btn_rndr = ttk.Button(self, image=self.rndr_btn_img)
        self.save_btn_img = icon_set('save')
        self.btn_save = ttk.Button(self, image=self.save_btn_img)
        self.delete_btn_img = icon_set('delete2')
        self.btn_delete = ttk.Button(self, image=self.delete_btn_img)
        self.btn_rndr.grid(column=0, row=0, sticky='e')
        self.btn_save.grid(column=1, row=0, sticky='e')
        self.btn_delete.grid(column=2, row=0, sticky='e')

class RolelineButtons(ttk.Frame):
    def __init__(self,master,button_w = 5,**kwargs):
        super().__init__(master,**kwargs)
        self.btn_rename_role = ttk.Button(self, width=button_w, text="R",
                                          command=lambda: self.rename_role(self.role['text']))
        self.btn_rename_role.grid(column=0, row=1)
        # self.btn_switch_voice = ttk.Button(self.btns,width=btns_w,text="V")
        # self.btn_switch_voice.grid(column=1,row=1)
        self.btn_del_role = ttk.Button(self.btns, width=button_w, text="X")
        self.btn_del_role.grid(column=1, row=1)
