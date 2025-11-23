from logic import signaling as sig
from logic.helpers import ScriptUpdaterObject, SignalBusMsg
from logic.db_models import QueryObject,TransformedScriptModel,Clones,ScriptLineModel


sig.new_signal('script-update-tempers',{'tmprs':ScriptUpdaterObject},"Updates the tempers list in script view")
sig.new_signal('script-update-voices',{'voices':ScriptUpdaterObject},"Updates the voices list in script view")
sig.new_signal('script-update-roles',{'roles':ScriptUpdaterObject},"Updates the voices list in script view")
sig.new_signal('script-event-bus',{'msg':SignalBusMsg},"Msg bus for menu interactions")
sig.new_signal('dialog-event-bus',{'msg':SignalBusMsg},"Msg bus for dialog interactions")
sig.new_signal('render-bus',{'msg':SignalBusMsg},"Msg bus for render interactions")
sig.new_signal('system-event-bus',{'msg':SignalBusMsg},"Msg bus for system / root level interactions")


sig.new_signal('script-inner-voice-switch',{'clonename':str},"Updates the voices list in script view")
sig.new_signal('script-inner-character-switch',{'clonename':str},"Updates the voices list in script view")
sig.new_signal('role-voice-switch',{'sco':ScriptUpdaterObject},"Updates the voices list in script view")
sig.new_signal('role-rename',{'sco':ScriptUpdaterObject},"Updates the voices list in script view")



import tkinter as tk
from tkinter import ttk

from logic.helpers import icon_set,ImgCache,main_dir
from gui import ScriptView, MainMenuBar,CloneView
from logic.datab.sqlite_adapt import fetch_data
from gui.config_view import Config,ConfigView

def test_script_db():
    qry = QueryObject(table='transformed',
                  search_column=['sid'],
                  search_column_value=[str(5)]
                  )
    out = fetch_data(qry, to_dict=True)
    ts = TransformedScriptModel()
    ts.from_db(out[0])
    return ts
sc = test_script_db()

# for s in Config.sections_list:
#     print(Config.sections[s])






root = tk.Tk()
root.tk.call('lappend', 'auto_path', f'{main_dir}/gui/tkthemes/awthemes-10.4.0/')
root.tk.call('package', 'require', 'awdark')
root.title("VoiceGenerator")
root.geometry('1920x1080')
root.config(menu=MainMenuBar(root))
s= ttk.Style()
s.theme_use('awdark')
s.configure("TNotebook", tabposition='n')
s.configure('ConfigSection.TButton',borderwidth=0)
s.configure('Title.TLabel',font=('Helvetica', 24))
#
# ff:ConfigView = ConfigView(root)
# ff.pack(expand=True,fill='both')

print(int(False))


main_views = ttk.Notebook(root,width=1920)
main_views.pack(expand=True, fill="both")

txt = CloneView(main_views,Clones)

outer_frm = ScriptView(main_views,sc,Clones)
main_views.add(outer_frm,text="Script",image=ImgCache.get_image('script'),compound='left', sticky='nswe')
main_views.add(txt,text="Voices",image=ImgCache.get_image('voices'),compound='left')
main_views.select(0)

def switch_tab(msg:SignalBusMsg):
    print(len(main_views.tabs()))
    if msg.event_name == 'tab_switch':

        if msg.data[0] != 2:
            main_views.select(msg.data[0])
        else:
            if len(main_views.tabs()) == 3:
                main_views.select(msg.data[0])


def _on_close_setting(tab):
    main_views.forget(tab)

def _on_open_settings(msg: SignalBusMsg):
    if msg.event_name == 'settings':
        cfg = ConfigView(root)
        main_views.add(cfg,text="Settings",image=ImgCache.get_image('settings'),compound='left', sticky='nswe')
        # cb = ttk.Button(cfg,image=ImgCache.get_image("close_small"),command=lambda :_on_close_setting(cfg))
        # cb.pack(side="right")
        main_views.select(2)




sig.subscribe('tab-switcher-root','system-event-bus',switch_tab)
sig.subscribe('settings-open','system-event-bus',_on_open_settings)

root.mainloop()
