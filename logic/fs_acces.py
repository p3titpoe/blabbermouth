import shutil
from pathlib import Path
from .helpers import main_dir

# print("MAINDOR::",main_dir)

PPATHS = {'voice_clones':f"{main_dir}/voice_clones/"}

def save_txt_file(path_to:str,text:str)->bool:
    out = False
    p = Path(path_to)
    with open(path_to,"w") as of:
        of.write(text)
        out = True
    return out

def open_scriptfile(path_to, output_to_list:bool=False)-> str|list:
    p = Path(path_to)
    if p.exists():
        with open(p.resolve(),"r") as infile:
            if output_to_list:
                out = infile.readlines()
            else:
                out = infile.read()
            return out

def copy_voice_file(path_from:str)->str|None:
    c_path = PPATHS['voice_clones']
    fnames = [ x.name for x in Path(c_path).iterdir()]
    p_from = Path(path_from)
    out = None
    if p_from.exists():
        p_to = c_path+p_from.name
        if p_from.name not in fnames:
            shutil.copy(p_from,p_to)
        out = p_from.name
    return out
