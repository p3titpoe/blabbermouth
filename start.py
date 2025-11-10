from logic import signaling as sig
from logic.helpers import ScriptUpdaterObject

sig.new_signal('script-update-tempers',{'tmprs':ScriptUpdaterObject},"Updates the tempers list in script view")
sig.new_signal('script-update-voices',{'voices':ScriptUpdaterObject},"Updates the voices list in script view")
sig.new_signal('script-inner-voice-switch',{'clonename':str},"Updates the voices list in script view")
sig.new_signal('script-inner-character-switch',{'clonename':str},"Updates the voices list in script view")



import tkinter as tk
from tkinter import ttk

from gui import ScriptView, TextView, MainMenuBar,CloneView
from logic.datab.sqlite_adapt import fetch_data
from logic.db_models import QueryObject,TransformedScriptModel,Clones,ScriptLineModel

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



main_views = ttk.Notebook(root,width=1920)
main_views.pack(expand=True, fill="both")

txt = CloneView(main_views,Clones)

outer_frm = ScriptView(main_views,sc,Clones)
# script = VerticalScrolledFrame(main_views)



main_views.add(txt,text="Character View")
main_views.add(outer_frm,text="Script View")
main_views.select(1)




# filters_tab = tk.Frame(notebook,width=400)
# filters_var = tk.StringVar(value="None")
# for filter in ["Blurring", "Sharpening"]:
#     ttk.Radiobutton(
#         filters_tab,
#         text=filter,
#         variable=filters_var,
#         value=filter,
#     ).pack(anchor="w", padx=20, pady=5)
#
# notebook.add(tools_tab, text="Tools")
# notebook.add(filters_tab, text="Characters")


root.mainloop()
