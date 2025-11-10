import tkinter as tk
import logic.db_models as models
from tkinter import ttk
from tkinter.simpledialog import askstring
from tkinter.messagebox import showinfo,askyesno
from logic.signaling import emit,subscribe
from logic.helpers import ScriptUpdaterObject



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

        self._make_heaaders()
        #
        # self.frm_result = ttk.Frame(self,name="result")
        # self.frm_result.grid(column=0, row=1,columnspan=7)
        #
        # self.btn_add = ttk.Button(self, text="New temper",command=self.add_temper)
        # self.btn_add.grid(column=0, row=2)

    def _make_heaaders(self):
        for i, c in enumerate(self._columns):
            tmprn = ttk.Label(self, text=c.upper())
            tmprn.grid(column=i, row=0, )

    def _make_table_row(self, master, line: models.VoiceTemperModel, row: int, new: bool = False):
        for i, h in enumerate(self._columns):
            attr = getattr(line, h)

            nr_cfg = ttk.Entry(master)
            nr_cfg.insert(tk.END, str(attr))
            nr_cfg.bind('<KeyRelease>', self._changed)
            nr_cfg.grid(column=i, row=row)

        tmpr_del = ttk.Button(self, text="X", command=lambda: self.delete_temper(row), )
        # tmpr_del.bind('<Button-1>', self.delete_temper)
        tmpr_del.grid(column=len(self._columns), row=row)

        tmpr_s = ttk.Button(self, text="+", command=lambda: self.save_temper(row))
        tmpr_s.grid(column=len(self._columns) + 1, row=row)

        tmpr_r = ttk.Button(self, text="T", command=lambda: self.test_temper(row))
        tmpr_r.grid(column=len(self._columns) + 2, row=row)

    def set_temperlib(self, vc: models.VoiceCloneModel):
        self._tmprs = vc.tempers
        self.make_table()

    def make_table(self, omit: int = None):
        tmp_list = [x for x in self._tmprs.tmprs]
        if omit is not None:
            tmp_list = [x for x in tmp_list if tmp_list.index(x) != omit]

        for w in self.winfo_children():
            w.destroy()

        self._make_heaaders()

        for i, tmr in enumerate(tmp_list):
            self._make_table_row(self, tmr, i + 1)

        self.btn_add = ttk.Button(self, text="New temper", command=self.add_temper)
        self.btn_add.grid(column=0, row=len(tmp_list) + 1)

        self._lastrow = len(tmp_list)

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

        self.lbl_combo = ttk.Label(self, text="Choose Voice :")
        self.lbl_combo.grid(column=1, row=1, sticky="e")

        self.chooser = ttk.Combobox(self, values=[k for k in clones.clones])
        self.chooser.bind('<<ComboboxSelected>>', self.voice_sel)
        # self.chooser.bind('<<ComboboxS>>', self.voice_sel)
        self.chooser.state(["readonly"])
        self.chooser.grid(column=2, row=1)

        self.chooser.current(0)
        vc = self.voice_sel(self.chooser)

    def make_char(self):
        self.sep = ttk.Separator(self, orient=tk.HORIZONTAL)
        self.sep.grid(column=1, row=2, columnspan=2, sticky="nswe")

        self.lbl_name = ttk.Label(self, text='Name :')
        self.lbl_name.grid(column=1, row=3)

        self.charname = ttk.Entry(self, width=60)
        self.charname.bind('<FocusOut>', self.check_clonename)
        self.charname.grid(column=2, row=3, sticky="w")

        self.lbl_desc = ttk.Label(self, text='Description :')
        self.lbl_desc.grid(column=1, row=4)

        self.descr = ttk.Entry(self, width=60)
        self.descr.grid(column=2, row=4, sticky="w")

        self.lbl_lan = ttk.Label(self, text="Language :")
        self.lbl_lan.grid(column=1, row=5)

        self.lang = ttk.Entry(self)
        self.lang.grid(column=2, row=5, sticky="w")

        self.sep2 = ttk.Separator(self, orient=tk.HORIZONTAL)
        self.sep2.grid(column=1, row=6, columnspan=2, sticky="nswe")

        self.lbl_tmprs = ttk.Label(self, text="Tempers :")
        self.lbl_tmprs.grid(column=1, row=7)
        self.tmprs = CloneTempers(self)
        self.tmprs.grid(column=2, row=8)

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
        self.rowconfigure(8, minsize=70)

    def voice_sel(self, event):
        if isinstance(event, ttk.Combobox):
            cb: ttk.Combobox = event
        else:
            cb: ttk.Combobox = event.widget

        vc: models.VoiceCloneModel = self.clones.by_name(cb.get())
        self.make_char()
        self.active_voice = self.clones.clones[vc.name]
        self.charname.delete(0, tk.END)
        self.descr.delete(0, tk.END)
        self.lang.delete(0, tk.END)
        self.charname.insert(tk.END, vc.name)
        self.descr.insert(tk.END, vc.descr)
        self.lang.insert(tk.END, vc.lang)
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

