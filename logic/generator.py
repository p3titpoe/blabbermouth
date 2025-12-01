from logic.signaling import subscribe
from logic.helpers import SignalBusMsg,RenderSignalObject
from logic.db_models import Clones,ScriptLineModel,Config
from pathlib import Path

def _dispatch(msg:SignalBusMsg):
    lib = {'single':render_single,
           'list':render_list,
           'test':render_test}

    if msg.event_name in lib:
        func = lib[msg.event_name]
        func(msg.data[0])

subscribe('generator-funcs','render-bus',_dispatch)

def render_single(line:RenderSignalObject)->bool:
    vc_path = Config.inner_settings.by_name('voices_path').value
    voice = Clones.by_name(line.voice)
    tmpr_cfg = voice.tempers.by_name(line.temper).get_config()
    vc_path = Path(f'{vc_path}{voice.file_path}')
    if vc_path.exists():
        dummy_generate(line.role,line.linenr,voice.file_path,tmpr_cfg,line.speech)
        out = True
    else:
        out = False
    return out

def render_list(data:list[RenderSignalObject])->bool:
    out = False
    for rl in data:
        out = render_single(rl)
    return out

def render_test():
    pass
# def render_role(data:list[ScriptLineModel])->bool:
#     return True



def  dummy_generate(role:str,seq:int,voice_path:str,temper_config:list,speech:str):
    print(role," :: ",voice_path," :: ",temper_config," :: ",speech)