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
# signal pass objects
#
########################################################

@dataclass
class RenderSignalObject:
    func:str = ""
    charname:str = ""
    settings:dict = field(init=False,default_factory=dict)


@dataclass
class ScriptUpdaterObject:
    data:list
    char:str = None
    voice:str = None
    mode:str = None

    def __post_init__(self):
        if self.char is None and self.voice is None:
            exit("Chsr or voice havre to be set")





