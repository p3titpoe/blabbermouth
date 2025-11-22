import tkinter as tk
import logic.db_models as models
from tkinter import ttk
from tkinter.simpledialog import askstring
from tkinter.filedialog import askopenfilename
from tkinter.messagebox import showinfo,askyesno
from pathlib import Path
from logic.signaling import emit,subscribe
from logic.helpers import ScriptUpdaterObject,ImgCache
from logic.fs_acces import copy_voice_file



class CloneTempers(ttk.Frame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self._lastrow = 0
        self._parent = master
        # self._tempers = vt
        # self._vc:models.VoiceCloneModel = None
        self._changed = False
        self._tmprs: models.TemperLibrary = None
        self._columns = ['label', 'cfg', 'exa', 'tmp']
        self._defaults = ['daname', 0.2, 0.4, 0.7]

        # self._make_heaaders()
        #
        # self.frm_result = ttk.Frame(self,name="result")
        # self.frm_result.grid(column=0, row=1,columnspan=7)
        #
        # self.btn_add = ttk.Button(self, text="New temper",command=self.add_temper)
        # self.btn_add.grid(column=0, row=2)

    def _make_heaaders(self):
        for i, c in enumerate(self._columns):
            tmprn = ttk.Label(self, text=c.upper())
            tmprn.grid(column=i, row=0)

    def _make_table_row(self, master, line: models.VoiceTemperModel, row: int, new: bool = False):
        # print("MASTER OF TEMPER ROW  ",master)
        for i, h in enumerate(self._columns):
            attr = getattr(line, h)

            nr_cfg = ttk.Entry(master)
            nr_cfg.insert(tk.END, str(attr))
            # nr_cfg.bind('<KeyRelease>', self._changed)
            nr_cfg.grid(column=i, row=row,pady=2,padx=2)

        tmpr_r = ttk.Button(self, image=ImgCache.get_image('render'), command=lambda: self.test_temper(row))
        tmpr_r.grid(column=len(self._columns), row=row)

        tmpr_s = ttk.Button(self, image=ImgCache.get_image('save'), command=lambda: self.save_temper(row))
        tmpr_s.grid(column=len(self._columns) + 1, row=row)

        tmpr_del = ttk.Button(self, image=ImgCache.get_image('tempers_delete'), command=lambda: self.delete_temper(row), )
        # tmpr_del.bind('<Button-1>', self.delete_temper)
        tmpr_del.grid(column=len(self._columns) + 2, row=row)


    def set_temperlib(self, vc: models.VoiceCloneModel):
        self._tmprs = vc.tempers
        self.make_table()

    def make_table(self, omit: int = None):
        # print(self.winfo_name())
        tmp_list = [x for x in self._tmprs.tmprs]
        if omit is not None:
            tmp_list = [x for x in tmp_list if tmp_list.index(x) != omit]

        for w in self.winfo_children():
            # print(w)
            w.destroy()

        self._make_heaaders()

        for i, tmr in enumerate(tmp_list):
            self._make_table_row(self, tmr, i + 1)

        self.btn_add = ttk.Button(self, text="New temper",image=ImgCache.get_image('tempers_add'), compound='left', command=self.add_temper)
        self.btn_add.grid(column=0, row=len(tmp_list) + 1)

        self._lastrow = len(tmp_list)
        self._changed = True

    def _set_changed(self):
        self._changed = True

    def delete_temper(self, line: int):
        mb = askyesno("Deletion", f"Delete temper named: {self._tmprs.tempers[line - 1]}")
        if mb:
            vt = self._tmprs.tempers[line - 1]
            if vt != 'normal':
                self._tmprs.remove(vt)
                vc: models.VoiceCloneModel = self._parent.active_voice
                sco = ScriptUpdaterObject(data=self._tmprs.tempers, voice=vc.name)
                print("DEL TEMP :: ", sco)
                emit('script-update-tempers', tmprs=sco)
                self.make_table()
            else:
                showinfo('Error', 'Default can not removed!')

    def save_temper(self, line: int):
        grid_line = line
        row: list[ttk.Entry] = []
        for w in self.winfo_children():
            w_row = w.grid_info()['row']
            if isinstance(w, ttk.Entry) and w_row == grid_line:
                row.append(w.get())
        gui_data = {self._columns[i]: float(e) if self._columns[i] != 'label' else e for i, e in enumerate(row)}
        t = self._tmprs.by_name(gui_data['label'])

        t.from_db(gui_data)
        res = t.save()
        if res > 0:
            t.reload(res)
            vc: models.VoiceCloneModel = self._parent.active_voice
            sco = ScriptUpdaterObject(data=self._tmprs.tempers, voice=vc.name)
            emit('script-update-tempers', tmprs=sco)
            print("SAVW TEMP :: ", sco)

            showinfo('Success', f'Temper {t.label} has been saved')

    def test_temper(self, line: int):
        pass

    def add_temper(self):
        mb = askstring("Add Temper", "Unique Temper name")
        if mb:
            if mb not in self._tmprs.tempers:
                self.add_temper_con(mb)
            else:
                showinfo("Name Exists!", f"Name : {mb} exists!")

    def add_temper_con(self, label: str):
        dta = {x: self._defaults[i] for i, x in enumerate(self._columns)}
        new_t = models.VoiceTemperModel(**dta)
        new_t.label = label

        if self._tmprs.add(new_t):
            self.make_table()


class CloneView(ttk.Frame):
    def __init__(self, master, clones: models.Clonelib, **kwargs):
        super().__init__(master, **kwargs)
        self.active_voice: models.VoiceCloneModel = None
        self.clones: models.Clonelib = clones
        self._new = False

        self.lbl_combo = ttk.Label(self,image=ImgCache.get_image('voices'), text="Edit Voice:",compound='left')
        self.lbl_combo.grid(column=1, row=1, sticky="e")

        self.chooser = ttk.Combobox(self, values=[k for k in clones.clones])
        self.chooser.bind('<<ComboboxSelected>>', self.voice_sel)
        # self.chooser.bind('<<ComboboxS>>', self.voice_sel)
        self.chooser.state(["readonly"])
        self.chooser.grid(column=2, row=1,sticky='w')

        self.sep = ttk.Separator(self, orient=tk.HORIZONTAL)
        self.lbl_name = ttk.Label(self, text='Name :')

        self.charname = ttk.Entry(self, width=60)
        self.charname.bind('<FocusOut>', self.check_clonename)

        self.lbl_desc = ttk.Label(self, text='Description :')
        self.descr = ttk.Entry(self, width=60)

        self.lbl_lan = ttk.Label(self, text="Language :")
        self.lang = ttk.Entry(self)

        self.lbl_path = ttk.Label(self,text="File :")
        self.path_line = ttk.Frame(self)
        self.path_line_lbl = ttk.Entry(self.path_line,state="readonly")
        bt_txt = "Import" if self._new else "Replace"
        self.path_line_btn = ttk.Button(self.path_line,text=bt_txt,image=ImgCache.get_image('file_search'), compound='left',command=self.voice_files)
        self.path_line_lbl.grid(column=0, row=0,sticky='w')
        self.path_line_btn.grid(column=1, row=0,sticky='e')


        self.sep2 = ttk.Separator(self, orient=tk.HORIZONTAL)

        self.lbl_tmprs = ttk.Label(self, text="Tempers :",image=ImgCache.get_image('tempers'),compound='left')
        self.tmprs = CloneTempers(self)

        self.voice_btns = ttk.Frame(self)
        self.btn_add_voice = ttk.Button(self.voice_btns,
                                        image=ImgCache.get_image('voices_add'),
                                        text='Add Voice',
                                        compound='left',
                                        command=self.new_voice)
        self.btn_save_voice = ttk.Button(self.voice_btns,
                                         image=ImgCache.get_image('save'),
                                         text='Save Voice',
                                         compound='left',
                                         command=self.save_voice)

        self.btn_delete_voice = ttk.Button(self.voice_btns,
                                         image=ImgCache.get_image('voices_delete'),
                                         text='Delete Voice',
                                         compound='left',
                                         command=self.delete_voice)
        self.btn_add_voice.grid(column=1,row=0)
        self.btn_save_voice.grid(column=2,row=0)
        self.btn_delete_voice.grid(column=3,row=0)
        self.voice_btns.grid_columnconfigure(0,weight=1,minsize=250)
        self.voice_btns.grid_columnconfigure(1,weight=1,minsize=50)
        self.voice_btns.grid_columnconfigure(2,weight=1,minsize=50)
        self.voice_btns.grid_columnconfigure(3,weight=1,minsize=50)


        ##### Grid LAyout
        self.sep.grid(column=1, row=2, columnspan=2, sticky="nswe")
        self.lbl_name.grid(column=1, row=3,sticky='e')
        self.charname.grid(column=2, row=3, sticky="w")
        self.lbl_desc.grid(column=1, row=4,sticky='e')
        self.descr.grid(column=2, row=4, sticky="w")
        self.lbl_lan.grid(column=1, row=5,sticky='e')
        self.lang.grid(column=2, row=5, sticky="w")
        self.lbl_path.grid(column=1,row=6, sticky='e')
        self.path_line.grid(column=2,row=6, sticky='w')

        self.lbl_tmprs.grid(column=1, row=7,sticky='e')
        self.tmprs.grid(column=2, row=8,sticky='w')
        self.sep2.grid(column=1, row=9, columnspan=2, sticky="we")
        self.voice_btns.grid(column=1,row=10,columnspan=2,sticky='e')
        ###### Grid config
        self.columnconfigure(0, weight=3, minsize=150)
        self.columnconfigure(1, weight=1, minsize=100)
        self.columnconfigure(2, weight=1, minsize=200)
        self.columnconfigure(3, weight=3, minsize=150)
        self.rowconfigure(0, minsize=10)
        self.rowconfigure(1, minsize=50)
        self.rowconfigure(2, minsize=50)
        self.rowconfigure(3, minsize=50)
        self.rowconfigure(4, minsize=50)
        self.rowconfigure(5, minsize=50)
        self.rowconfigure(6, minsize=60)
        self.rowconfigure(7, minsize=60)
        self.rowconfigure(8, minsize=80)
        self.rowconfigure(9, minsize=50)
        self.rowconfigure(10, minsize=50)

        self.chooser.current(0)
        vc = self.voice_sel(self.chooser)


    def voice_sel(self, event):
        if isinstance(event, ttk.Combobox):
            cb: ttk.Combobox = event
        else:
            cb: ttk.Combobox = event.widget

        vc: models.VoiceCloneModel = self.clones.by_name(cb.get())
        # if not isinstance(self.tmprs,CloneTempers):
        #     self.make_char()
        self.active_voice = self.clones.clones[vc.name]
        self.charname.delete(0, tk.END)
        self.descr.delete(0, tk.END)
        self.lang.delete(0, tk.END)
        self.path_line_lbl.configure(state='normal')
        self.path_line_lbl.delete(0, tk.END)
        self.charname.insert(tk.END, vc.name)
        self.descr.insert(tk.END, vc.descr)
        self.lang.insert(tk.END, vc.lang)
        print("CLONVIEW::filepath",vc.file_path)
        self.path_line_lbl.insert(tk.END, vc.file_path)
        self.path_line_lbl.configure(state='readonly')
        # self.tmprs = CloneTempers(self)
        self.tmprs.set_temperlib(vc)

    def check_clonename(self, event):
        ol_name = self.active_voice.name
        nu_name = self.charname.get()
        if ol_name != nu_name:
            mb = showinfo('Name changed!', f'Name changed to {nu_name}')
            if mb:
                old_list = [c for c in models.Clones.clones]
                old_idx = old_list.index(ol_name)
                self.active_voice.name = nu_name
                nu_reg = {k if k != ol_name else nu_name: c for k, c in models.Clones.clones.items()}
                models.Clones._clones = nu_reg
                self.chooser.configure(values=[x for x in models.Clones.clones])
                self.chooser.current(old_idx)

    def voice_files(self):
        fdlg = askopenfilename(initialdir='~/Desktop',filetypes=[('Wav','*.wav'),('All','*.*')])
        fdlg_p = Path(fdlg)
        if fdlg_p.exists():
            if fdlg_p.name.split(".")[1] in ['wav','wave']:
                self.path_line_lbl.configure(state='normal')
                self.path_line_lbl.delete(0,tk.END)
                self.path_line_lbl.insert(tk.END,fdlg)
                self.path_line_lbl.configure(state='readonly')
            else:
                showinfo('INFO',f'{fdlg_p.name} is not a Wave file.')

    def new_voice(self):
        self._new = True
        new_voice_name = askstring('New Voice','New voice name')
        if new_voice_name not in models.Clones.clones_list and new_voice_name is not None:
            cvc = models.VoiceCloneModel(name=new_voice_name,descr="def",file_path=new_voice_name,lang='eng')
            models.Clones.add_clone(cvc)
            models.Clones.clones[new_voice_name].save()
            vt = models.VoiceTemperModel(label='normal',cfg=0.2,exa=0.5,tmp=0.7)
            models.Clones.clones[new_voice_name].tempers.add(vt)
            self.chooser.configure(values=models.Clones.clones_list)
            newe_pos = models.Clones.clones_list.index(new_voice_name)
            self.chooser.current(newe_pos)
            self.voice_sel(self.chooser)

    def save_voice(self):
        v = self.chooser.get()
        vc = self.clones.by_name(v)
        trans = {'name':self.charname.get(),
                 'lang': self.lang.get(),
                 'descr':self.descr.get()}

        vpath = self.path_line_lbl.get()

        if self._new and  vpath == "":
            showinfo('Alert', "You must choose a WAV-File for the Voice. ")

        elif vpath != "":
            if vpath != vc.file_path:
                cp = copy_voice_file(vpath)
                if cp is not None:
                    trans['file_path']= cp
                    self.path_line_lbl.configure(state="normal")
                    self.path_line_lbl.delete(0,tk.END)
                    self.path_line_lbl.insert(tk.END,cp)
                    self.path_line_lbl.configure(state="readonly")
                if self._new:
                    sco = ScriptUpdaterObject(data=self.clones.clones_list, char=self.charname.get())
                    emit('script-update-voices', voices=sco)

        for k, v in trans.items():
            setattr(vc, k, v)
        vc.save()
        self._new = False

    def delete_voice(self):
        sel  = self.chooser.get()
        # sel_pos = self.clones.clones_list.index(sel)
        sel_pos = 0
        mb = askyesno("Delete",f"Do you want to delete {sel} ?")
        if mb:
            self.clones.delete_clone(sel)
            self.chooser.configure(values=self.clones.clones_list)
            self.chooser.current(sel_pos)
            self.voice_sel(self.chooser)
            sco = ScriptUpdaterObject(data=self.clones.clones_list, char=sel)
            emit('script-update-voices',voices=sco)
            showinfo("Info",f"{sel} deleted")
