import tkinter as tk
from tkinter import ttk
from math import cos, pi, sin
from typing import Iterator
from logic.helpers import ImgCache
from time import sleep
from threading import Thread,active_count


class RoundedCanvas(tk.Canvas):
    minimum_steps = 10  # lower values give pixelated corners

    @staticmethod
    def get_cos_sin(radius: int) -> Iterator[tuple[float, float]]:
        steps = max(radius, RoundedCanvas.minimum_steps)
        for i in range(steps + 1):
            angle = pi * (i / steps) * 0.5
            yield (cos(angle) - 1) * radius, (sin(angle) - 1) * radius

    def create_rounded_box(self, x0: int, y0: int, x1: int, y1: int, radius: int, color: str) -> int:
        points = []
        cos_sin_r = tuple(self.get_cos_sin(radius))
        for cos_r, sin_r in cos_sin_r:
            points.append((x1 + sin_r, y0 - cos_r))
        for cos_r, sin_r in cos_sin_r:
            points.append((x1 + cos_r, y1 + sin_r))
        for cos_r, sin_r in cos_sin_r:
            points.append((x0 - sin_r, y1 + cos_r))
        for cos_r, sin_r in cos_sin_r:
            points.append((x0 - cos_r, y0 - sin_r))
        return self.create_polygon(points, fill='',outline='white',width=5)


class Notification(tk.Toplevel):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.geometry("320x150")
        self.wait_visibility(self)
        self.wm_attributes('-alpha', 0.0)
        self.transient(master)
        self.overrideredirect(True)
        self.configure(bg='#33393b',borderwidth=4,relief='ridge')
        # self.configure(bg='#33393b')
        self._times = {'wait':2.0,
                       'in':0.6,
                       'in_inc':0.1,
                       'out':0.6,
                       'out_inc':0.1}

        # canv = RoundedCanvas(self,bg='#33393b',width=320,height=150)
        # canv.create_rounded_box(5,5,320,140,30,'#33393b')
        # canv.pack(fill='both')
        self.noti_icon = ttk.Label(self)
        sep=ttk.Separator(self,orient='vertical')

        self.noti_lbl = ttk.Label(self)
        sep2= ttk.Separator(self,orient='horizontal')
        self.noti_message = ttk.Label(self)

        self.noti_icon.grid(column=0,row=0,rowspan=3,sticky='news')
        sep.grid(column=1,row=0,rowspan=3,sticky='news')
        self.noti_lbl.grid(column=2,row=0,sticky='ew')
        sep2.grid(column=2,row=1,sticky='news')
        self.noti_message.grid(column=2,row=2,sticky='news')

        self.rowconfigure(0,weight=1,minsize=30)
        self.rowconfigure(1,weight=0,minsize=5)
        self.rowconfigure(2,weight=150)
        self.columnconfigure(0,weight=1)
        self.columnconfigure(1,weight=0,minsize=10)
        self.columnconfigure(2,weight=2,minsize=200)
        self.place_window(self,master)
        self.show(follow=True)
        self.grab_set()

    def show(self,follow=False):
        arg_lst = [self._times['in_inc'],self._times['in'],0.0]
        if follow:
            arg_lst.append(self.wait)
        tt = Thread(target=self.dimmer,args =arg_lst)
        tt.start()


    def hide(self,follow=False):
        arg_lst = [self._times['out_inc'], self._times['out'], 1.0]
        if follow:
            arg_lst.append(self.destroyer)
        tt = Thread(target=self.dimmer,args = arg_lst)
        tt.start()

    def destroyer(self,follow=False):

        self.destroy()

    def wait(self,follow=False):
        arg_lst = [self._times['wait']]
        if follow:
            arg_lst.append(self.hide)
        tt = Thread(target=self.waiter,args =arg_lst)
        tt.start()

    def waiter(self,wait,func=None):
        sleep(wait)
        if func is not None:
            func()

    def dimmer(self,inc:float,time:float,start:float=1.0,func=None):
        max_opacity = 1.0
        steps = round((max_opacity / inc),0)
        sleep_time = time / steps
        if start > 0.0:
            inc = 0-inc
        count = 0
        # sleep(5)
        while count <= steps:
            start += inc
            self.set_alpha(start)
            # print(f"STEP {count} of {steps}, sleeptime {sleep_time}")
            count += 1
            sleep(sleep_time)
        if func is not None:
            func(follow=True)

    def set_alpha(self,alpa:float):
        # self.wait_visibility(self)
        self.wm_attributes('-alpha', alpa)
        self.update_idletasks()

    def calc_intital(self,w, parent):
        parent_geo,px,py = parent.geometry().split("+")
        my_geo,mx,my = self.winfo_geometry().split("+")
        print(parent_geo,px,py)
        print(my_geo,mx,my)
        minwidth = w.winfo_reqwidth()
        minheight = w.winfo_reqheight()
        maxwidth = w.winfo_vrootwidth()
        maxheight = w.winfo_vrootheight()
        x = float(px)+1600-20
        y = float(py)+1080-minwidth/2
        return [x,y]

    def place_window(self,w, parent):
        w.wm_withdraw() # Remain invisible while we figure out the geometry
        w.update_idletasks() # Actualize geometry information
        w.wm_maxsize(w.winfo_vrootwidth(), w.winfo_vrootheight())
        x,y = self.calc_intital(w,parent)
        w.wm_geometry('+%d+%d' % (x, y))
        w.wm_deiconify()  # Become visible at the desired location
