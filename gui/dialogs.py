import tkinter as tk
from tkinter import ttk
from tkinter.messagebox import showerror
from tkinter.filedialog import askdirectory
from gui.logic import place_window
from logic.db_models import get_script_list,Clones
from logic.config import Config
from logic.signaling import subscribe,emit,unsubscribe
from logic.helpers import ImgCache,RenderSignalObject,SignalBusMsg
from logic.fs_acces import transform_size
from json import dumps
from pathlib import Path



class BaseTTKDialog(tk.Toplevel):
    """
      Custom ttk based dialog
      Based on this:
      https://rodstephensbooks.com/custom_dialog.html
    """

    def __init__(self, master, buttons:str='OkCancel' , **kwargs):
        super().__init__(master, **kwargs)
        self.result = None
        self._init_growth = False
        self._init_pos = []
        self.configure(bg='#33393b')
        self.transient(master)


        self.dlg_body = ttk.Frame(self)
        self.dlg_footer = ttk.Frame(self)
        self.dlg_body.grid(column=0, row=0, sticky='news')
        self.dlg_footer.grid(column=0, row=1, sticky='news')

        if buttons == 'OkCancel':
            self.btn_ok = ttk.Button(self.dlg_footer, text="OK", width=20, command=self._on_ok)
            self.btn_cancel = ttk.Button(self.dlg_footer, text="Cancel", width=20, command=self._on_cancel)
            self.btn_ok.grid(column=0, row=0, sticky='news', pady=8, padx=(8, 2))
            self.btn_cancel.grid(column=1, row=0, sticky='news', pady=8, padx=(2, 8))

        elif buttons == 'YesNo':
            self.btn_ok = ttk.Button(self.dlg_footer, text="Yes", width=20, command=self._on_ok)
            self.btn_deny = ttk.Button(self.dlg_footer, text="No", width=20, command=self._on_cancel)
            self.btn_ok.grid(column=0, row=0, sticky='news', pady=8, padx=(8, 2))
            self.btn_cancel.grid(column=1, row=0, sticky='news', pady=8, padx=(2, 8))

        elif buttons == 'Ok':
            self.btn_ok = ttk.Button(self.dlg_footer, text="Ok", width=20, command=self._on_ok)
            self.btn_ok.grid(column=0, row=0,columnspan=2, sticky='news', pady=8, padx=(8, 2))

        self.dlg_footer.columnconfigure(0, weight=1)
        self.dlg_footer.columnconfigure(1, weight=1)
        self.dlg_footer.rowconfigure(0, weight=1, minsize=15)

        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=3)
        self.rowconfigure(1, weight=0, minsize=15)

        wdgt = self.make_body(self.dlg_body)
        wdgt.focus_set()

        self.bind('<Escape>', self._on_close)
        self.grab_set()
        place_window(self,master)
        self._chk_w()

    def _on_close(self, ev):
        self._on_cancel()

    def _chk_w(self):
        dim = self.winfo_geometry().split("+")[0]
        w,h = dim.split("x")
        # print(dim)
        self.columnconfigure(0,weight=1,minsize=int(w)-10)

    def _on_ok(self):
        '''Validate the user's entries and close the dialog.'''
        if not self.validate():
            mb = showerror('Save Error',
                           'Could not create a new script.\nPlease check if:\n- a title is set\n-at least one role defined')
            return

        # Close the dialog.
        self.withdraw()
        self.update_idletasks()
        self._on_cancel()

    def _pre_close_hook(self):
        pass

    def _on_cancel(self):
        self._pre_close_hook()
        self.destroy()

    def show(self) -> dict:
        '''Display the dialog, wait for it to end, and return its results.'''
        self.wait_window()
        return self.result

    def grow(self, height):
        old_geo = self.winfo_geometry()
        # print(old_geo)
        g, x, y = old_geo.split("+")
        if not self._init_growth:
            self._init_pos = [x, y]
            self._init_growth = True
        w, h = g.split("x")
        new_h = int(h) + 30
        x, y = self._init_pos
        new_geo = f"{w}x{new_h}+{x}+{y}"
        self.geometry(new_geo)

    def validate(self):
        return True

    def make_body(self, parent):
        """ Has to return the widget with primary focus"""
        pass

class ScriptSelectionTTKDialog(BaseTTKDialog):
    def __init__(self, master, **kwargs):
        self.sc_list = get_script_list()
        revv = {v: k for k, v in self.sc_list.items()}
        # self._values = [self.sc_list[k] for k in Config.inner_settings.by_name('script_history').value]
        self._values = [v for v in revv]
        self._trans = {i: revv[v] for i, v in enumerate(self._values)}
        super().__init__(master, **kwargs)

    def make_body(self,parent):
        lbl_script = ttk.Label(parent,text='Choose script : ',image=ImgCache.get_image('script'),compound='left')
        lbl_script.pack(fill='x',expand=True,pady=5,padx=5)
        sep = ttk.Separator(parent,orient='horizontal')
        sep.pack(fill='x',expand=True,pady=5,padx=5)
        self.cmb = ttk.Combobox(parent,values=self._values)
        self.cmb.current(0)
        self.cmb.bind("<<ComboboxSelected>>",self._on_list_chose)
        self.cmb.pack(fill='both',expand=True,pady=5,padx=5)
        return self.cmb

    def _on_list_chose(self,event):
        self._on_ok()

    def validate(self):
        out = False
        rg = self.cmb.current()
        if rg in self._trans:
            idx = self._trans[rg]
            # print("IDX  ",idx)
            self.result = idx
            out = True
        return out

class ScripDialogLine(ttk.Frame):
    def __init__(self, master,role:str=None, **kwargs):
        super().__init__(master, **kwargs)
        self.lbl_role=ttk.Label(self,text='Role',image=ImgCache.get_image('roles'),compound='left')
        self.lbl_voice=ttk.Label(self,text='Voice',image=ImgCache.get_image('voices'),compound='left')
        self.title_e = ttk.Entry(self)
        if role is not None:
            print(role)
            self.title_e.delete(0,tk.END)
            self.title_e.insert(tk.END,role)
        self.cmb = ttk.Combobox(self,state='readonly', values=Clones.clones_list)
        self.cmb.current(0)
        self.btn_del = ttk.Button(self,image=ImgCache.get_image('close_small'), command=self._close_win)

        self.lbl_role.grid(column=0,row=0,sticky='nw',padx=5,pady=5)
        self.title_e.grid(column=1,row=0,sticky='ew',padx=5,pady=5)
        self.lbl_voice.grid(column=2,row=0,sticky='nw',padx=5,pady=5)
        self.cmb.grid(column=3,row=0,sticky='ew',padx=5,pady=5)
        self.btn_del.grid(column=4,row=0,sticky='ew',padx=5,pady=5)

        self.columnconfigure(0,weight=1,minsize=40)
        self.columnconfigure(1,weight=1,minsize=40)
        self.columnconfigure(2,weight=1,minsize=40)
        self.columnconfigure(3,weight=1,minsize=40)
        self.columnconfigure(3,weight=1,minsize=40)




    def _close_win(self):
        self.destroy()

    def save(self)->list:
        out = [self.title_e.get(),
               self.cmb.get()]
        if out[0] == "":
            out =[]
        return out

class EmptyScriptTTKDialog(BaseTTKDialog):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.geometry("610x480")
        self.resizable(False,True)
        # self.title = "New Empty Script"

    def make_body(self,parent):
        self._listnr = 0
        p_section = Config.by_name('paths')

        lbl_script=ttk.Label(parent,text="Script Label",image=ImgCache.get_image('script'),compound='left')
        lbl_script.grid(column=0, row=self._listnr,sticky='news',padx=5,pady=10)
        self._listnr += 1
        self.name_e = ttk.Entry(parent,width=30)
        self.name_e.grid(column=0,row=self._listnr,sticky='news',padx=5,pady=5)
        self._listnr += 1
        sep = ttk.Separator(parent,orient='horizontal')
        sep.grid(column=0,row=self._listnr,sticky='news',padx=5)
        self._listnr += 1
        lbl_workdir= ttk.Label(parent,image=ImgCache.get_image('paths'),text="Working Directory",compound='left')
        lbl_workdir.grid(column=0, row=self._listnr,sticky='news',padx=5,pady=10)
        self._listnr += 1
        self.wkd = ttk.Frame(parent)
        self.workdir_entry = ttk.Entry(self.wkd)
        self.workdir_entry.insert(tk.END,p_section.by_name('work_folder').value)
        self.workdir_entry.pack(side='left',fill='x', expand=True)
        self.btn_dlg = ttk.Button(self.wkd,image=ImgCache.get_image('paths'),command= self.change_working_dir)
        self.btn_dlg.pack(side='right')
        self.wkd.grid(column=0, row=self._listnr,sticky='news',padx=5,pady=10)
        self._listnr += 1
        sep = ttk.Separator(parent, orient='horizontal')
        sep.grid(column=0, row=self._listnr, sticky='news', padx=5)
        self._listnr += 1
        lbl_roles=ttk.Label(parent,text="Roles",image=ImgCache.get_image('roles'),compound='left')
        lbl_roles.grid(column=0, row=self._listnr,sticky='news',padx=5,pady=10)
        self._listnr += 1
        self._roles_fr = ttk.Frame(parent)
        self._roles_fr.grid(column=0,row=self._listnr,sticky='news',padx=5)

        self.add_role_line()
        self._listnr += 1

        self._btn = ttk.Button(parent, width=15, image=ImgCache.get_image('roles_add'), command=self.add_role_line)
        self._btn.grid(column=0,row=self._listnr, sticky="e")
        self._listnr += 1
        sep = ttk.Separator(parent,orient='horizontal')
        sep.grid(column=0,row=self._listnr,columnspan=2,sticky='ew',padx=5)
        self._listnr += 1

        return self.name_e

    def add_role_line(self,roel:str= None):
        rl = ScripDialogLine(self._roles_fr,roel)
        rl.pack(fill='x',side='top')
        actual_h = self._roles_fr.winfo_height()
        if actual_h >= 130:
            # print(actual_h)
            self.grow(actual_h)

    def change_working_dir(self):
        p_section = Config.by_name('paths')
        path = askdirectory(initialdir=p_section.by_name('work_folder').value)
        if path:
            self.workdir_entry.delete(0,tk.END)
            self.workdir_entry.insert(tk.END, path)

    def validate(self):
        has_title = False
        has_one_valid_role = False
        has_valid_dir = False
        out = False

        if self.name_e.get() != "":
            has_title = True

        role_list = {}
        for w in self._roles_fr.winfo_children():
            res = w.save()
            if len(res) == 2:
                role,voice = res
                if role not in role_list:
                    role_list[role] = voice

        if len(role_list) >0:
            has_one_valid_role = True

        chk_path = Path(self.workdir_entry.get())
        if chk_path.exists():
            has_valid_dir = True

        if has_title and has_one_valid_role and has_valid_dir:
            out = True
            self.result = {'label':self.name_e.get(),
                           'workdir':self.workdir_entry.get(),
                           'chars':dumps(role_list)}
        return out

class RenderProgress(BaseTTKDialog):
    def __init__(self, master,msg:str,rndr:SignalBusMsg ,**kwargs):
        self.msg = msg
        self._rndr = rndr
        self._update_calls = 0
        super().__init__(master,buttons='Ok', **kwargs)
        self.geometry("300x120")
        self.transient(master)
        self.bar_increment = 100/len(self._rndr.data[0])
        if len(self._rndr.msg_option) != 0 and 'role' in self._rndr.msg_option:
            self.msg += f" ROLE: {self._rndr.msg_option['role']}"
        subscribe('RenderDialog','dialog-update-bus',self.update_progress)
        # self.show()


    def make_body(self, parent):
        self.msg_lbl = ttk.Label(parent,text=self.msg)
        self.msg_lbl.pack(fill='both',padx=5)
        self.prog = ttk.Progressbar(parent,orient='horizontal',mode='determinate',value=0)
        self.prog.pack(fill='x')
        # self.prog.start(25)
        return self.prog

    def _pre_close_hook(self):
        unsubscribe('RenderDialog')

    def update_progress(self,msg:SignalBusMsg):
        self._update_calls += 1
        self.prog.step(self.bar_increment)
        if self._update_calls == len(self._rndr.data[0]):
            self.msg_lbl['text'] = "Finished!"
            self.prog['value'] = 100
        # self.prog['value'] = self._update_calls * self.bar_incremen

class AskString(BaseTTKDialog):
    def __init__(self, master,msg:str ,**kwargs):
        self.msg = msg
        super().__init__(master, **kwargs)
        self.geometry("372x120")
        self.transient(master)
        self.show()

    def make_body(self, parent):
        msg_lbl = ttk.Label(parent,text=self.msg)
        msg_lbl.pack(fill='both',padx=5)
        self.askentry = ttk.Entry(parent)
        self.askentry.pack(fill='x',padx=5)
        return self.askentry

    def validate(self):
        out = False

        if self.askentry.get() != "":
            self.result = self.askentry.get()
            out = True

        return out

class AskList(BaseTTKDialog):
    def __init__(self, master,msg:str,opts:list ,**kwargs):
        self.msg = msg
        self._list_options = opts
        super().__init__(master ,**kwargs)
        self.geometry("300x120")
        self.transient(master)
        self.show()


    def make_body(self, parent):
        msg_lbl = ttk.Label(parent,text=self.msg)
        msg_lbl.pack(fill='both',padx=5)
        self.askentry = ttk.Combobox(parent,values=self._list_options,state='readonly')
        self.askentry.current(0)
        self.askentry.bind('<<ComboboxSelected>>',self._on_cb_sel)
        self.askentry.pack(fill='x')
        return self.askentry

    def _on_cb_sel(self,event):
        self._on_ok()

    def validate(self):
        out = False
        if self.askentry.get() != "":
            self.result = self.askentry.get()
            out = True
        return out

class ShowInfo(BaseTTKDialog):
    def __init__(self, master,msg:str ,**kwargs):
        self.msg = msg
        super().__init__(master ,**kwargs)
        self.show()


    def make_body(self, parent):
        msg_lbl = ttk.Label(parent,text=self.msg)
        msg_lbl.pack(fill='both',padx=5)
        return msg_lbl


class FileDialog(BaseTTKDialog):
    def __init__(self, master,inital_dir:str,show_files:bool=True ,**kwargs):
        self._initdir = inital_dir
        self._listdir = {}
        self._listfiles = {}
        self.show_hidden = False
        self._show_files = show_files
        super().__init__(master ,**kwargs)
        self.geometry("610x610")

        self.show()

    def make_body(self, parent):
        # parent.configure(width=450)
        lbl_dir_selector = ttk.Label(parent,text='Directory')
        dirlist = self._make_selector_links(self._initdir)
        self.dir_selector = ttk.Combobox(parent,values=dirlist)
        sc = 0 if len(dirlist)-1 < 0 else len(dirlist)-1
        self.dir_selector.current(sc)
        self.dir_selector.configure(state='readonly')
        self.dir_selector.bind("<<ComboboxSelected>>",self._on_switch_directory_selector)
        lbl_dir_selector.grid(column=0, row=0, sticky='news',padx=5,pady=5)
        self.dir_selector.grid(column=1,row=0,columnspan=3,sticky='news', padx=5,pady=5)
        sep = ttk.Separator(parent,orient='horizontal')
        sep.grid(column=0, row=1, columnspan=4,sticky='news',padx=5,pady=5)

        dir_diplpay = ttk.Frame(parent)
        headers = ['Kind','Size']
        self.dirwin = ttk.Treeview(dir_diplpay,columns=('1','2'))
        self.dirwin.heading("#0",text='Filename')
        self.dirwin.heading('1', text='Kind',anchor="center")
        self.dirwin.heading('2', text='Size',anchor="center")
        self.dirwin.column("#0", width=300)
        self.dirwin.column('1', width=200,anchor='center')
        self.dirwin.column('2', width=100,anchor='e')
        self.dirwin.bind("<Double-1>", self._on_item_doubleclick)
        self.dirwin.bind("<ButtonRelease-1>", self._on_item_click)
        # self.dirwin.grid(column=0,row=2,columnspan=3,sticky='news',padx=5,pady=5)
        self.dirwin.pack(fill='both',side='top')
        dir_diplpay.grid(column=0,row=2,columnspan=4,sticky='news',padx=5,pady=5)
        sep = ttk.Separator(parent, orient='horizontal')
        sep.grid(column=0, row=3, columnspan=4, sticky='news', padx=5, pady=5)

        btn_frame = ttk.Frame(parent,padding=(90,2))
        btn_new_dir = ttk.Button(btn_frame,image=ImgCache.get_image('paths'),command=self._new_dir)
        btn_new_dir.grid(column=0, row=0,  sticky='news', padx=5, pady=5)
        img = 'eye_closed' if not self.show_hidden else 'eye'
        self.btn_show_hidden = ttk.Button(btn_frame,image=ImgCache.get_image(img),command=self._toggle_hidden)
        self.btn_show_hidden.grid(column=1, row=0,  sticky='news', padx=5, pady=5)
        btn_frame.columnconfigure(0,weight=1,minsize=50)
        btn_frame.columnconfigure(1,weight=1,minsize=50)
        btn_frame.grid(column=0,row=4,columnspan=4,sticky='news')
        sep = ttk.Separator(parent, orient='horizontal')
        sep.grid(column=0, row=5, columnspan=4, sticky='news', padx=5, pady=5)

        self.selected_dir = ttk.Label(parent,text="Selection")
        self.selected_dir.grid(column=0,row=6,sticky='news',padx=5,pady=5)
        self.selected_dir_entry = ttk.Entry(parent)
        self.selected_dir_entry.grid(column=1,row=6,columnspan=3,sticky='news',padx=5,pady=5)

        parent.columnconfigure(0,weight=0)
        parent.columnconfigure(1,weight=1,minsize=100)
        parent.columnconfigure(2,weight=1,minsize=100)
        parent.columnconfigure(3,weight=1,minsize=130)
        parent.rowconfigure(index=0,weight=0)
        parent.rowconfigure(index=1,weight=0)
        parent.rowconfigure(index=2,weight=0)
        parent.rowconfigure(index=3,weight=0)
        parent.rowconfigure(index=4,weight=0)
        parent.rowconfigure(index=5,weight=0)
        parent.rowconfigure(index=6,weight=0)

        pp = Path(self._initdir)
        self._fill_dir_diplay(pp)
        self.delset_dire_entry(pp)
        return self.dir_selector

    def _on_switch_directory_selector(self,event):
        pp = Path(self.dir_selector.get())
        print("LL :::: ", pp)
        if pp.is_dir():
            self.delset_dire_entry(pp)
            self._fill_dir_diplay(pp)

    def _fill_dir_diplay(self,ppath:Path):
        self.dirwin.delete(*self.dirwin.get_children())
        self._listdir = {}
        self._listfiles = {}
        for b in ppath.iterdir():
            if b.is_dir():
                if b.name[0] == "." and self.show_hidden:
                    self._listdir[b.name] = {'path':b,'image':'file_search','type':'---','size':'0 MB'}
                elif b.name[0] != ".":
                    self._listdir[b.name] = {'path': b, 'image': 'file_search', 'type': '---', 'size': '0 MB'}

            else:
                if self._show_files:
                    if b.name[0] == "." and self.show_hidden:
                        self._listfiles[b.name] = {'path': b, 'image': 'file', 'type': 'file', 'size':'0 MB'}
                    elif b.name[0] != ".":
                        self._listfiles[b.name] = {'path':b,'image':'file','type':b.name.split(".")[-1],'size':transform_size(b.stat().st_size)}

        s_dicts = sorted([k for k in self._listdir])
        s_files = sorted([k for k in self._listfiles])
        self.dirwin.insert('', 'end', image=ImgCache.get_image('file_back'), text= "..", values=('---',))
        self._listdir['..'] = {'path':ppath.parent,'image':'file_back','type':'---'}
        for k in s_dicts:
            entry = self._listdir[k]
            self.dirwin.insert('', 'end',image=ImgCache.get_image(entry['image']), text=entry['path'].name, values=(entry['type'],entry['size']) )
        for k in s_files:
            entry = self._listfiles[k]
            self.dirwin.insert('', 'end', image=ImgCache.get_image(entry['image']), text=entry['path'].name, values=(entry['type'],entry['size']))

    def _fetch_item_path(self,selected_items)->Path:
        item_iid = selected_items[0]  # Get the first selected item
        item_details = self.dirwin.item(item_iid)  # Get item details
        item_name = item_details.get("text")  # Get displayable text
        item_values = item_details.get("values")  # Get displayable text
        ptype = item_values[0]
        if ptype == '---':
            pp:Path = self._listdir[item_name]['path']
        else:
            pp:Path = self._listfiles[item_name]['path']
        return pp

    def _on_item_doubleclick(self,event):
        selected_items = self.dirwin.selection()
        if selected_items:
            p = self._fetch_item_path(selected_items)
            if p.is_dir():
                self._fill_dir_diplay(p)
                rlist = self._make_selector_links(str(p))
                self.dir_selector.configure(values=rlist)
                self.dir_selector.set(rlist[-1])

                self.delset_dire_entry(p)

    def _on_item_click(self,event):
        selected_items = self.dirwin.selection()
        if selected_items:
            p = self._fetch_item_path(selected_items)
            self.delset_dire_entry(p)

    def delset_dire_entry(self,p:Path):
        self.selected_dir_entry.delete(0, tk.END)
        self.selected_dir_entry.insert(tk.END, str(p))

    def _sort_alpha(self):
        pass

    def _make_selector_links(self,path:str)->list:
        rootp = Path(path)
        print(rootp)
        dirlist = []
        if rootp.is_dir():
            dirs = str(rootp).split("/")
            for i, ll in enumerate(dirs):
                # print(i,ll)
                if i == 0:
                    dirlist.append("/")
                elif i == 1:
                    dirlist.append(f"/{ll}")
                else:
                    p = f"{dirlist[-1]}/{ll}"
                    dirlist.append(p)
            print(dirlist)
        return dirlist

    def _new_dir(self):
        sel = self.selected_dir_entry.get()
        # print(sel)
        if sel != "" and Path(sel).is_dir():
            name = AskString(self,'New directory name:')
            if name:
                new_dir = Path(f'{sel}/{name}')
                if not new_dir.is_dir():
                    new_dir.mkdir()
                    rlist = self._make_selector_links(str(new_dir))
                    self.dir_selector.configure(values=rlist)
                    self.dir_selector.current(len(rlist)-1)
                    self._fill_dir_diplay(new_dir)
                else:
                    showerror(message=f"Direcotry {new_dir} exists")

    def _toggle_hidden(self):
        self.show_hidden = True if not self.show_hidden else False
        img = 'eye_closed' if not self.show_hidden else 'eye'
        self.btn_show_hidden.configure(image=ImgCache.get_image(img))
        sel = self.selected_dir_entry.get()
        if sel != "" and Path(sel).is_dir():
            self._fill_dir_diplay(Path(sel))

    def validate(self):
        out = False
        if self.selected_dir_entry.get() != "":
            self.result = self.selected_dir_entry.get()
            out = True
        return out


def mkDialog(msg:SignalBusMsg,root):
    lib= {'ShowInfo':ShowInfo,}

    if msg.event_name in lib:
        dlg = lib[msg.event_name]
        dlg(root,msg=msg.data[0])
