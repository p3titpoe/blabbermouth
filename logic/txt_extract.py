import re


script_tree = {}
char_tree = {}
print(__file__)

def read_file(filepath:str)->list:
    out = []
    with open(filepath,"r") as fp:
        out = fp.readlines()
    return out

def add_to_register(txt:str,reg:str)->None:
    added = {'role':reg,'temper':'normal', 'speech':txt}
    print(added)
    storenmbr = len(script_tree)+1
    script_tree[storenmbr] = added


def reconstruct_script(txt:list):
    tmp = ""
    name = ""
    empty_lines_counter = 0
    empty_lines_max = 3
    for i,line in enumerate(txt):

        if line == "\n":
            empty_lines_counter += 1

        if line[0:2] == "::":
            if tmp != "" and name !="":
                add_to_register(tmp,name)
                tmp = ""
                empty_lines_counter = 0
            name:str = line[2:-1]
        else:
            if empty_lines_counter <= empty_lines_max:
                tmp += line
            if i == len(txt)-1:
                add_to_register(tmp,name)

def extract_chars():
    for k,v in script_tree.items():
        if v['role'] not in char_tree:
            char_tree[v['role']] = []
        char_tree[v['role']].append({'temper':v['temper'],"speech":v['speech']})

