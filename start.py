from logic import signaling as sig
from logic.helpers import ScriptUpdaterObject, SignalBusMsg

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


from pathlib import Path

from logic.config import Config
from gui import VgenApp
from gui import place_window



path = Path(__file__)
vc_path = f"{path.parent}/voice_clones/"
if Config.inner_settings.by_name('voices_path').value != vc_path:
    Config.inner_settings.by_name('voices_path').value = vc_path
    Config.inner_settings.save_settings()

root=VgenApp()
place_window(root)

def print_subscribers():
    for k,v in sig.subscribers.parent._lnks.items():
        print(k," --> ",v)
root.mainloop()
