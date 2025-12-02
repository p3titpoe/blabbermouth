from tkinter import ttk


def init_style()->ttk.Style:
    s= ttk.Style()
    s.theme_use('awdark')
    s.configure("TNotebook", tabposition='n')
    s.configure('ConfigSection.TButton',borderwidth=0)
    s.configure('Treeview', rowheight=35)
    s.configure('Title.TLabel',font=('Helvetica', 24))
    s.element_create("close", "image", "img_close",
                         ("active", "pressed", "!disabled", "img_closepressed"),
                         ("active", "!disabled", "img_closeactive"), border=8, sticky='')
    s.layout("CustomNotebook", [("CustomNotebook.client", {"sticky": "nswe"})])
    s.layout("CustomNotebook.Tab", [
        ("CustomNotebook.tab", {
            "sticky": "nswe",
            "children": [
                ("CustomNotebook.padding", {
                    "side": "top",
                    "sticky": "nswe",
                    "children": [
                        ("CustomNotebook.focus", {
                            "side": "top",
                            "sticky": "nswe",
                            "children": [
                                ("CustomNotebook.label", {"side": "left", "sticky": ''}),
                                ("CustomNotebook.close", {"side": "left", "sticky": ''}),
                            ]
                        })
                    ]
                })
            ]
        })
    ])
    s.configure("CustomNotebook", tabposition='n')


    return s