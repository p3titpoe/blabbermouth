import re

file = "/home/petrit/Productions/Stories_from_the_pit/exports/test.txt"

tree = []
script_tree = {}

main_char = 'Narrator'


def read_file(filepath:str)->str:
    out = ""
    with open(filepath,"r") as fp:
        out = fp.read()
    return out

def get_altchars(txt:str)->list:
    altchars = re.findall(r"(--(Female-[0-9]|Male-[0-9]))", txt)
    altchars_names = [x[1] for x in altchars]
    return altchars_names


def add_to_register(txt:str,reg:str)->None:
    added = {'role':reg,'temper':'normal', 'speech':txt}
    print(added)
    storenmbr = len(script_tree)+1
    script_tree[storenmbr] = added


def reconstruct(txt:str):
    #Separate by parragraphs

    para_split = ":::"
    # main_split = re.split(regx,txt)
    main_split = txt.split(para_split)
    print(len(main_split))

    for narra in main_split:
        alts = get_altchars(narra)
        if narra != "":
            print(alts)
            print(narra)
        # if len(alts) >0:
        #     old_txt = ""
        #     old_splt = ""
        #     for i,a in enumerate(alts):
        #         splt = f"::{a}::"
        #         rgx = f"::{a}::"
        #         # print(splt)
        #         spl = spl = re.split(rgx,narra)
        #         print("SPL::: " , spl)
        #         if i == 0:
        #             if len(alts) == 1:
        #                 add_to_register(spl[0], main_char)
        #                 add_to_register(spl[1], a)
        #             if len(alts) > 1:
        #                 old_txt = narra.replace(spl[0], "")
        #                 old_splt = a
        #         else:
        #
        #             if len(spl) == 1:
        #                 add_to_register(spl[0], old_splt)
        #             if len(spl) == 2:
        #                 # print(spl)
        #                 old_splt = a
        #                 add_to_register(spl[1],a)
    #
    #                 # # print("ELSE SPLIT :: {i} :: {} :: ",spl)
    #                 # add_to_register(sppl[0], old_splt)
    #                 # old_splt = a
    #                 # if len(sppl) == 1:
    #                 #     add_to_register(sppl[0], old_splt)
    #                 # if len(sppl) == 2:
    #                 #     old_splt = a
    #                 #     add_to_register(sppl[1], splt)
    #     else:
    #         if narra != "":
    #             add_to_register(narra,main_char)


ff = read_file(file)
reconstruct(ff)
# for k,v in script_tree.items():
#     print(f"Cue Number: {k} - {v['role']} : {v['speech']}")
# bb = re.split(r"::Narrator::",ff)
# for b in bb :
#     for
#     rgx = r"::Male-1::"
#     spl = re.split(rgx,b)
#     # if len(spl) == 2:
#     print(f"SPL :: counts: {len(spl)} :: {spl}")
# # print(bb)


