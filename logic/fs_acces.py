from pathlib import Path

def save_file(path_to:str,text:str)->bool:
    out = False
    p = Path(path_to)
    with open(path_to,"w") as of:
        of.write(text)
        out = True
    return out

def open_file(path_to, output_to_list:bool=False)-> str|list:
    p = Path(path_to)
    if p.exists():
        with open(p.resolve(),"r") as infile:
            if output_to_list:
                out = infile.readlines()
            else:
                out = infile.read()
            return out

