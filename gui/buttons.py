import tkinter as tk
from tkinter import ttk
from tkinter.filedialog import FileDialog
from dataclasses import dataclass,field
from tkinter.simpledialog import askstring
from logic.helpers import ScriptUpdaterObject,ImgCache,icon_set
from logic import signaling as sig

class VoicesDlg(FileDialog):
    def __init__(self, master,initialdir:str, **kwargs):
        super().__init__(master, **kwargs)
        pass


