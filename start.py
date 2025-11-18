from logic import signaling as sig
from logic.helpers import ScriptUpdaterObject, SignalBusMsg
from logic.db_models import QueryObject,TransformedScriptModel,Clones,ScriptLineModel


sig.new_signal('script-update-tempers',{'tmprs':ScriptUpdaterObject},"Updates the tempers list in script view")
sig.new_signal('script-update-voices',{'voices':ScriptUpdaterObject},"Updates the voices list in script view")
sig.new_signal('script-update-roles',{'roles':ScriptUpdaterObject},"Updates the voices list in script view")
sig.new_signal('script-event-bus',{'msg':SignalBusMsg},"Msg bus for menu interactions")
sig.new_signal('dialog-event-bus',{'msg':SignalBusMsg},"Msg bus for dialog interactions")
sig.new_signal('render-bus',{'msg':SignalBusMsg},"Msg bus for render interactions")


sig.new_signal('script-inner-voice-switch',{'clonename':str},"Updates the voices list in script view")
sig.new_signal('script-inner-character-switch',{'clonename':str},"Updates the voices list in script view")
sig.new_signal('role-voice-switch',{'sco':ScriptUpdaterObject},"Updates the voices list in script view")
sig.new_signal('role-rename',{'sco':ScriptUpdaterObject},"Updates the voices list in script view")



import tkinter as tk
from tkinter import ttk

from logic.helpers import icon_set,ImgCache
from gui import ScriptView, TextView, MainMenuBar,CloneView
from logic.datab.sqlite_adapt import fetch_data

def test_script_db():
    qry = QueryObject(table='transformed',
                      search_column=['sid'],
                      search_column_value=[str(5)]
                      )
    out = fetch_data(qry,to_dict=True)
    ts = TransformedScriptModel()
    ts.from_db(out[0])
    return ts



sc = test_script_db()


root = tk.Tk()
root.tk.call('lappend', 'auto_path', '/home/petrit/Code/voice_generator/gui/tkthemes/awthemes-10.4.0/')
root.tk.call('package', 'require', 'awdark')
root.title("VoiceGenerator")
root.geometry('1920x1080')
root.config(menu=MainMenuBar(root))
s= ttk.Style()
s.theme_use('awdark')
s.configure("TNotebook", tabposition='n')
s.configure('Render.TButton',image=icon_set('render'))



main_views = ttk.Notebook(root,width=1920)
main_views.pack(expand=True, fill="both")

txt = CloneView(main_views,Clones)

outer_frm = ScriptView(main_views,sc,Clones)
# script = VerticalScrolledFrame(main_views)



main_views.add(txt,text="Voices",image=ImgCache.get_image('voices'),compound='left')
main_views.add(outer_frm,text="Script",image=ImgCache.get_image('script'),compound='left', sticky='nswe')
main_views.select(0)


root.mainloop()
