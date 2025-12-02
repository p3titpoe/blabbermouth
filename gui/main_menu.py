import tkinter as tk
from tkinter.messagebox import showinfo
from tkinter.simpledialog import askinteger,askstring
from logic.signaling import subscribe,emit,subscribers
from logic.txt_extract import read_file,reconstruct_script
from logic.helpers import SignalBusMsg, ImgCache, ImageCache
from logic.db_models import get_script_list,TransformedScriptModel
from logic.config import Config, ConfigSection
from .dialogs import ScriptSelectionTTKDialog,EmptyScriptTTKDialog,AskList,FileDialog, AskString
from pathlib import Path

class RecentFiles(tk.Menu):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.config(tearoff=False)
        subscribe("RecentFiles","menu-event-bus",self.refresh)
        self._make_history()

    def _make_history(self):
        order = Config.inner_settings.by_name('script_history').value
        scripts = get_script_list()
        # print(order)
        for b in order:
            if b in scripts.keys():
                sc = scripts[b]
                self.add_command(label=sc,command=lambda :self.open_script(b))

    def refresh(self,msg:SignalBusMsg):
        if msg.event_name == "recent_files_refresh":
            self.delete(0,'end')
            self._make_history()

    def open_script(self,sid:int):
        emit('system-event-bus', msg=SignalBusMsg(event_name='script_switch', data=[sid]))

class FileMenu(tk.Menu):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.config(tearoff=False)
        self.add_command(label='Open Script', image=ImgCache.get_image('script_load'),compound='left',command=self.open_script)
        self.add_cascade(label='Recent...', image=ImgCache.get_image('recent'),compound='left',menu=RecentFiles(self))
        self.add_separator()
        self.add_command(label='New Script from text',image=ImgCache.get_image('script_export'),compound='left',command=self.new_from_txt)
        self.add_command(label='New Script Project',image=ImgCache.get_image('script_duplicate'),compound='left',command=self.new_empty)
        self.add_separator()
        self.add_command(label='Save Script', image=ImgCache.get_image('save'),compound='left',command=self.save_script)
        # self.add_command(label='Duplicate Script' , image=ImgCache.get_image('script_duplicate'),compound='left', command=self.new_from_txt)
        self.add_separator()
        self.add_command(label='Export to text',command=self.export_text,image=ImgCache.get_image('script_export_to_txt'),compound='left')
        self.add_command(label='Export to ..',command=self.export_mod,image=ImgCache.get_image('script_export'),compound='left')
        self.add_separator()

        self.add_command(label='Settings',image=ImgCache.get_image('settings'),compound='left',command=self.show_settings)
        self.add_command(label='Exit',image=ImgCache.get_image('exit'),compound='left',command=master.master.destroy)

    def new_from_txt(self):
        fdlg = FileDialog(self.master,Config.by_name('paths').by_name('work_folder').value)
        if fdlg.result is not None:
            fdlg_p = Path(fdlg.result)
            if fdlg_p.exists():
                if fdlg_p.name.split(".")[1] in ['txt','text']:

                    new_ts = TransformedScriptModel(label='New Script fromt Text', autoload=False)
                    imported_txt = read_file(fdlg.result)
                    sc = reconstruct_script(imported_txt)
                    new_ts.from_txt(sc)

                    empty_dlg = EmptyScriptTTKDialog(self)
                    # print(new_ts.chars)
                    for k in new_ts.chars.roles:
                        empty_dlg.add_role_line(k)
                    new_sc = empty_dlg.show()
                    if new_sc:
                        new_ts.from_db(new_sc)
                        new_ts.save()

                    gg = [k for k in get_script_list()]
                    # # print(":::-----:::: ",gg)
                    sct:ConfigSection = Config.sections['views']
                    if sct.by_name('focus_new_script').value:
                        emit('system-event-bus',msg=SignalBusMsg(event_name='script_switch',data=[gg[-1]]))

    def new_empty(self):
        v = EmptyScriptTTKDialog(self.master.master).show()
        if v:
            new_ts = TransformedScriptModel(label=v['label'], autoload=False)
            new_ts.from_db(v)
            new_ts.save()

            gg = [k for k in get_script_list()]
            sct: ConfigSection = Config.sections['views']
            if sct.by_name('focus_new_script').value:
                emit('system-event-bus', msg=SignalBusMsg(event_name='script_switch', data=[gg[-1]]))

    def open_script(self):
        sid = ScriptSelectionTTKDialog(self.master.master).show()
        print("SID  ",sid)
        if sid is not None:
            emit('system-event-bus', msg=SignalBusMsg(event_name='script_switch', data=[sid]))

    def save_script(self):
        emit('system-event-bus',msg=SignalBusMsg(event_name='script_save',data=[]))

    def show_settings(self):
        emit('system-event-bus', msg=SignalBusMsg(event_name='tab_switch', data=[2]))

    def export_text(self):
        pass

    def export_mod(self):
        pass

class EditMenu(tk.Menu):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.config(tearoff=False)

        self.add_command(label='Add new Voice', image=ImgCache.get_image('voices_add'),compound='left',command=self.add_clone,)
        self.add_command(label='Add new Role', image=ImgCache.get_image('roles_add'),compound='left',command=self.add_character)
        self.add_command(label='Add Scriptline', image=ImgCache.get_image('line_add'),compound='left',command=self.add_line_to_script)


    def add_line_to_script(self):
        msg = SignalBusMsg('line_add')
        emit('script-event-bus', msg=msg)

    def add_clone(self):
        pass

    def add_character(self):
        pass


class RenderMenu(tk.Menu):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.config(tearoff=False)

        self.add_command(label='Render Role', image=ImgCache.get_image('roles'),compound='left',command=self._on_render_role)
        self.add_command(label='Render Script', image=ImgCache.get_image('script'),compound='left',command= self._on_render_script)

    def _on_render_script(self):
        emit('script-event-bus',msg=SignalBusMsg(event_name='script_render',data=[]))

    def _on_render_role(self):
        emit('script-event-bus', msg=SignalBusMsg(event_name='role_render', data=[]))


class ViewMenu(tk.Menu):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.config(tearoff=False)


        self.add_command(label='Script', image=ImgCache.get_image('script'),compound='left',command=lambda :self.call_view('Script'))
        self.add_command(label='Voices', image=ImgCache.get_image('voices'),compound='left',command=lambda :self.call_view('Voices'))
        self.add_command(label='Settings', image=ImgCache.get_image('settings'),compound='left',command=lambda :self.call_view('Settings'))

    def call_view(self,name:str):
        order = ['Script','Voices','Settings']
        emit('system-event-bus',msg=SignalBusMsg(event_name='tab_switch',data=[order.index(name)]))



class MainMenuBar(tk.Menu):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.config(tearoff=False)
        self.add_cascade(label='File', menu=FileMenu(self))
        self.add_cascade(label='Edit', menu=EditMenu(self))
        self.add_cascade(label='Render', menu=RenderMenu(self))
        self.add_cascade(label='Views', menu=ViewMenu(self))


class ConetxtMenu(tk.Menu):
    def __init__(self, master, who:str, **kwargs):
        super().__init__(master, **kwargs)
        self.config(tearoff=False)

        if who=='script':
            self._add_script_commands()

        elif who.find('line') == 7:
            self._add_script_commands()
            self.add_command(label='Delete Scriptline',image=ImgCache.get_image('line_delete'),compound='left', command=lambda: self.delete_scriptline(who))

        elif who == 'rolectrl' or who.find('line') == 5:
            self.add_command(label='Add Role', command=self.add_role, image= ImgCache.get_image('roles_add'),compound='left')
            self.add_command(label='Delete Role', command=self.delete_role, image= ImgCache.get_image('roles_delete'),compound='left')

        else:
            if isinstance(who,str):
                print(who.find('line'))

        self.add_separator()
        self.add_command(label='Save Script',image=ImgCache.get_image('save') ,command=self.save_script,compound='left')
        self.add_command(label='Export Script', image=ImgCache.get_image('script_export') ,command=self.export_script,compound='left')
        self.add_separator()
        self.add_command(label='Reload Script',image=ImgCache.get_image('rename'),compound='left', command= self.reload_script)
        self.add_separator()
        self.add_command(label='Clear Script',image=ImgCache.get_image('save') ,command=self.clear_script,compound='left')

        self.bind("<Leave>",self.mouse_out)

    def _add_script_commands(self):
        self.add_command(label='Add Line',image=ImgCache.get_image('line_add'),compound='left', command=self.add_scriptline)

    def mouse_out(self,event):
        self.destroy()

    def save_script(self):
        msg = SignalBusMsg('script_save')
        emit('script-event-bus',msg=msg)

    def export_script(self):
        msg = SignalBusMsg('script_export')
        emit('script-event-bus',msg=msg)

    def add_scriptline(self):
        msg = SignalBusMsg('line_add')
        emit('script-event-bus', msg=msg)

    def delete_scriptline(self,who:str):
        msg = SignalBusMsg('line_delete',[who])
        emit('script-event-bus', msg=msg)

    def add_role(self):
        msg = SignalBusMsg('line_add')
        emit('script-event-bus', msg=msg)

    def clear_script(self):
        msg = SignalBusMsg('script_clear')
        emit('script-event-bus', msg=msg)

    def reload_script(self):
        msg = SignalBusMsg('script_reload')
        emit('script-event-bus', msg=msg)

    def delete_role(self):
        pass



