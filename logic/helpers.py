from logic.datab import sqlite_adapt as DB
from dataclasses import dataclass,field
from pathlib import Path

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
# Class to use for db models
#
########################################################


@dataclass
class Character:
    name:str
    voice:str



