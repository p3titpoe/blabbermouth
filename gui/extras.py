import tkinter as tk
from tkinter import ttk
from tkinter.messagebox import askyesno,showinfo
from logic.signaling import emit,subscribe,unsubscribe,subscribers,signals
from logic import db_models as models
from logic.helpers import ScriptUpdaterObject,SignalBusMsg
from .helpers import ScriptLineTk
from .roles_view import RoleLineTk,RoleControl