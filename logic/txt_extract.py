import re

script_tree = {}
char_tree = {}
# print(__file__)

def read_file(filepath:str)->list:
    out = []
    with open(filepath,"r") as fp:
        out = fp.readlines()
    return out

def add_to_register(txt:str,reg:str,tmpr:str)->None:
    added = {'char':reg,'temper':tmpr, 'speech':txt}
    # print(added)
    storenmbr = len(script_tree)+1
    script_tree[storenmbr] = added


def reconstruct_script(txt:list):
    actif:dict|None = None
    olname:str = ""
    tmp = ""
    tmpr = 'normal'
    oltmpr = ''
    name = ""
    for i,line in enumerate(txt):
        if line[0:2] == "::":
            expl: list[str] = line.split("::")
            tmpr = 'normal'
            name = expl[1].strip("\n")

            if len(expl) == 3:
                tmpr = expl[2].strip("\n")

            if i == 0:
                olname = name
                oltmpr = tmpr

            if name != olname or oltmpr != tmpr:
                add_to_register(tmp,olname,oltmpr)
                olname = name
                oltmpr = tmpr
                tmp = ""
        else:
            if line not in ["\n", " \n", "  \n"]:
                tmp += line
            if i == len(txt) - 1:
                add_to_register(tmp, name, tmpr)

    return script_tree


def extract_chars()->dict:
    for k,v in script_tree.items():
        if v['char'] not in char_tree:
            char_tree[v['char']] = []
        char_tree[v['char']].append({'temper':v['temper'],"speech":v['speech']})
    return char_tree
