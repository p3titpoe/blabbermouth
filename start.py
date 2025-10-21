from logic.txt_extract import read_file,reconstruct_script,extract_chars,char_tree,script_tree
from logic.converters import generate_altvoice,generate_narrator
file = "/mnt/data/Productions/Stories_from_the_pit/exports/test.txt"

ff = read_file(file)
reconstruct_script(ff)
extract_chars()

actif_char = char_tree['Narrator']
for i,x in enumerate(actif_char):
    generate_narrator(x['speech'],'Narrator',i)
print(actif_char)


