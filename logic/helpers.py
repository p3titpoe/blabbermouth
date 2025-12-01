from dataclasses import dataclass,field
from PIL import ImageTk,Image
from pathlib import Path
from tkinter import PhotoImage

main_dir = Path(__file__).parent.parent
clones_dir = Path(f"{main_dir}/voice_clones")

def extract_voices()->list:
    out = []
    for x in clones_dir.iterdir():
        out.append(x.name[:-4])
    return sorted(out)

def get_voice_clone(name:str)->str:
    return f"{clones_dir}/{name}.wav"

#########################################################
#
# signal pass objects
#
########################################################
def icon_set(name:str)->PhotoImage:
    p= f"{main_dir}/gui/iconfont/"
    file = f"{p}{name}.png"
    rndr_img = PhotoImage(file=file)
    return rndr_img

@dataclass
class ImageCache:
    _reg:dict = field(init=False,default_factory=dict)
    _path:str = f"{main_dir}/gui/iconfont/"
    images:tuple = field(init=False,default_factory=tuple)

    def __post_init__(self):
        pass


    @property
    def avaiable(self)->list[str]:
        return [x for x in self._reg]

    @property
    def lib(self)->dict:
        return self._reg

    def get_image(self,name:str)->PhotoImage:
        out:PhotoImage
        if name not in self.avaiable:
            out = self.load_img(name)
        else:
           out = self._reg[name]

        return out

    def load_img(self,name:str)->PhotoImage:
        file = f"{self._path}{name}.png"
        # rndr_img = PhotoImage(file=file)
        limg = Image.open(file)
        limg.apply_transparency()
        rndr_img = ImageTk.PhotoImage(limg)
        if name not in self._reg:
            self._reg[name] = rndr_img
        return self._reg[name]

    def rt_tabs(self):
        self.images = (
            PhotoImage("img_close", data='''
                        R0lGODlhCAAIAMIBAAAAADs7O4+Pj9nZ2Ts7Ozs7Ozs7Ozs7OyH+EUNyZWF0ZWQg
                        d2l0aCBHSU1QACH5BAEKAAQALAAAAAAIAAgAAAMVGDBEA0qNJyGw7AmxmuaZhWEU
                        5kEJADs=
                        '''),
            PhotoImage("img_closeactive", data='''
                        R0lGODlhCAAIAMIEAAAAAP/SAP/bNNnZ2cbGxsbGxsbGxsbGxiH5BAEKAAQALAAA
                        AAAIAAgAAAMVGDBEA0qNJyGw7AmxmuaZhWEU5kEJADs=
                        '''),
            PhotoImage("img_closepressed", data='''
                        R0lGODlhCAAIAMIEAAAAAOUqKv9mZtnZ2Ts7Ozs7Ozs7Ozs7OyH+EUNyZWF0ZWQg
                        d2l0aCBHSU1QACH5BAEKAAQALAAAAAAIAAgAAAMVGDBEA0qNJyGw7AmxmuaZhWEU
                        5kEJADs=
                    ''')
        )
ImgCache = ImageCache()


#########################################################
#
# signal pass objects
#
########################################################

@dataclass
class RenderSignalObject:
    linenr:int = 0
    role:str = ""
    voice:str = ""
    file_path:str =""
    temper:str= ""
    temper_cfg:dict = field(init=False,default_factory=dict)
    speech:str= ""


    def from_SLModel(self,scl:object):
        kys = [k  for k in self.__dict__ if k[0] != "_" ]
        for k in kys:
            attr = k
            if k == 'role':
                attr = 'char'
            if hasattr(scl,attr):
                val = getattr(scl,attr)
                setattr(self,k,val)


@dataclass
class ScriptUpdaterObject:
    data:list
    event_name:str
    char:str = None
    voice:str = None
    mode:str = None

    def __post_init__(self):
        if self.char is None and self.voice is None:
            exit("Chsr or voice havre to be set")

@dataclass
class SignalBusMsg:
    event_name:str = None
    data:list = None
    _msg_option:dict = field(init=False,default_factory=dict)

    def __post_init__(self):
        if self.event_name is None:
            exit("ScriptBusMsg needs a function name")
        if self.data is None:
            self.data = []

    @property
    def msg_option(self)->dict:
        return self._msg_option

    @msg_option.setter
    def msg_option(self, value:dict):
        if isinstance(value,dict) and len(value) < 3:
            self._msg_option = value




