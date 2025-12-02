import tkinter as tk
from gui.config_view import ConfigView
from logic.helpers import ImgCache,main_dir
from logic import signaling as sig
from logic.helpers import SignalBusMsg
from gui import ScriptView, MainMenuBar,CloneView,ClosableTabsNotebook,init_style,mkDialog


class VgenApp(tk.Tk):
    
    def __init__(self,**kwargs):
        super().__init__( **kwargs)

        self.tk.call('lappend', 'auto_path', f'{main_dir}/gui/tkthemes/awthemes-10.4.0/')
        self.tk.call('package', 'require', 'awdark')
        self.wm_attributes('-alpha', 1.0)
        # root.wm_attributes("-topmost", True)
        # root.wm_attributes("-transparent", True)
        
        self.title("VoiceGenerator")
        self.geometry('1920x1080')
        self.config(menu=MainMenuBar(self))
        ImgCache.rt_tabs()
        s = init_style()
        
        self.main_views = ClosableTabsNotebook(self,width=1920)
        self.main_views.pack(expand=True, fill="both")
        
        txt = CloneView(self.main_views)
        
        outer_frm = ScriptView(self.main_views)
        self.main_views.add(outer_frm,text="Script",image=ImgCache.get_image('script'),compound='left', sticky='nswe')
        self.main_views.add(txt,text="Voices",image=ImgCache.get_image('voices'),compound='left')

        sig.subscribe('tab-switcher-root', 'system-event-bus', self.switch_tab)
        sig.subscribe('diag-root', 'dialog-event-bus', self.open_dlg)
        self.main_views.select(0)



    def switch_tab(self,msg:SignalBusMsg):
        print("SWITCH_TAB ", msg)
        if msg.event_name == 'tab_switch':
            indices = [i for i,x in enumerate(self.main_views.tabs())]
            lib = {0:[ScriptView,'Scripts'],
                   1:[CloneView,'Voices'],
                   2:[ConfigView,"Settings"]}
            win, name = lib[msg.data[0]]
    
            if msg.data[0] not in indices:
                winobj = win(self.main_views)
                if len(self.main_views.tabs())-1 < msg.data[0]:
                    self.main_views.add(winobj,text=name,image=ImgCache.get_image(name.lower()),compound='left')
                else:
                    self.main_views.insert(pos=msg.data[0],child=winobj,text=name,image=ImgCache.get_image(name.lower()),compound='left')
    
            self.main_views.select(msg.data[0])
    
    
    def open_dlg(self,msg:SignalBusMsg):
        mkDialog(msg,self)
    

