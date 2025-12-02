from logic import signaling as sig
from logic.helpers import ScriptUpdaterObject, SignalBusMsg
# from logic.db_models import QueryObject,TransformedScriptModel,Clones,ScriptLineModel

sig.new_signal('script-event-bus',{'msg':SignalBusMsg},"Msg bus for menu interactions")
sig.new_signal('srciptline-event-bus',{'msg':ScriptUpdaterObject},"Msg bus for system / root level interactions")
sig.new_signal('script-inner-voice-switch',{'clonename':str},"Updates the voices list in script view")
sig.new_signal('script-inner-character-switch',{'clonename':str},"Updates the voices list in script view")
sig.new_signal('roleline-event-bus',{'msg':ScriptUpdaterObject},"Msg bus for system / root level interactions")
sig.new_signal('dialog-event-bus',{'msg':SignalBusMsg},"Msg bus for dialog interactions")
sig.new_signal('dialog-update-bus',{'msg':SignalBusMsg},"Msg bus for dialog interactions")
sig.new_signal('render-bus',{'msg':SignalBusMsg},"Msg bus for render interactions")
sig.new_signal('system-event-bus',{'msg':SignalBusMsg},"Msg bus for system / root level interactions")
sig.new_signal('menu-event-bus',{'msg':SignalBusMsg},"Msg bus for system / root level interactions")

import tkinter as tk
from tkinter import ttk
# from logic import generator as gen
from logic.db_models import Config
from pathlib import Path

from gui.config_view import Config,ConfigView
from logic.helpers import icon_set,ImgCache,main_dir
from gui import ScriptView, MainMenuBar,CloneView,ClosableTabsNotebook,init_style,mkDialog
from gui import place_window
from gui.dialogs import FileDialog,AskString
from logic.datab.sqlite_adapt import fetch_data
from logic.fs_acces import transform_size



path = Path(__file__)
vc_path = f"{path.parent}/voice_clones/"
if Config.inner_settings.by_name('voices_path').value != vc_path:
    Config.inner_settings.by_name('voices_path').value = vc_path
    Config.inner_settings.save_settings()

root = tk.Tk()
root.tk.call('lappend', 'auto_path', f'{main_dir}/gui/tkthemes/awthemes-10.4.0/')
root.tk.call('package', 'require', 'awdark')
root.wm_attributes('-alpha', 1.0)
# root.wm_attributes("-topmost", True)
# root.wm_attributes("-transparent", True)

root.title("VoiceGenerator")
root.geometry('1920x1080')
root.config(menu=MainMenuBar(root))
ImgCache.rt_tabs()
s = init_style()

main_views = ClosableTabsNotebook(root,width=1920)
main_views.pack(expand=True, fill="both")

txt = CloneView(main_views)

outer_frm = ScriptView(main_views)
main_views.add(outer_frm,text="Script",image=ImgCache.get_image('script'),compound='left', sticky='nswe')
main_views.add(txt,text="Voices",image=ImgCache.get_image('voices'),compound='left')
main_views.select(0)

def switch_tab(msg:SignalBusMsg):
    # print(len(main_views.tabs()))
    print("SWITCH_TAB ", msg)
    if msg.event_name == 'tab_switch':
        indices = [i for i,x in enumerate(main_views.tabs())]
        lib = {0:[ScriptView,'Scripts'],
               1:[CloneView,'Voices'],
               2:[ConfigView,"Settings"]}
        win, name = lib[msg.data[0]]

        if msg.data[0] not in indices:
            winobj = win(main_views)
            if len(main_views.tabs())-1 < msg.data[0]:
                main_views.add(winobj,text=name,image=ImgCache.get_image(name.lower()),compound='left')
            else:
                main_views.insert(pos=msg.data[0],child=winobj,text=name,image=ImgCache.get_image(name.lower()),compound='left')

        main_views.select(msg.data[0])


def open_dlg(msg:SignalBusMsg):
    mkDialog(msg,root)

sig.subscribe('tab-switcher-root','system-event-bus',switch_tab)
sig.subscribe('diag-root','dialog-event-bus',open_dlg)
place_window(root)

# mm = FileDialog(root,inital_dir=Config.by_name('paths').by_name('work_folder').value)
# mm = AskString(root,"NAme")
# print(mm)
def print_subscribers():
    for k,v in sig.subscribers.parent._lnks.items():
        print(k," --> ",v)
root.mainloop()
