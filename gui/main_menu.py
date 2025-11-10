import tkinter as tk
from logic.fs_acces import open_file,save_file

class FileMenu(tk.Menu):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.config(tearoff=False)

        self.add_command(label='New Project from text',command=self.new_from_txt)
        self.add_command(label='New Empty Project',command=self.new_empty)
        self.add_separator()
        self.add_command(label='Export to text',command=self.export_text)
        self.add_command(label='Export to ..',command=self.export_mod)
        self.add_separator()

        self.add_command(label='Settings',command=self.show_settings)
        self.add_command(label='Exit',command=master.destroy)

    def new_from_txt(self):
        pass

    def new_empty(self):
        pass

    def show_settings(self):
        pass

    def export_text(self):
        pass

    def export_mod(self):
        pass

class EditMenu(tk.Menu):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.config(tearoff=False)

        self.add_command(label='Add new voice clone',command=self.add_clone)
        self.add_command(label='Add new character',command=self.add_character)
        self.add_separator()
        self.add_command(label='Add line to script',command=self.add_line_to_script)


    def add_line_to_script(self):
        pass

    def add_clone(self):
        pass

    def add_character(self):
        pass



class MainMenuBar(tk.Menu):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.config(tearoff=False)
        self.add_cascade(label='File', menu=FileMenu(self))
        self.add_cascade(label='Edit', menu=EditMenu(self))


