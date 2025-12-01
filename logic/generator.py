from logic.signaling import subscribe,emit
from logic.helpers import SignalBusMsg,RenderSignalObject
from logic.db_models import Clones,ScriptLineModel,Config
from pathlib import Path
from threading import Thread
from time import sleep
from random import randrange

def _dispatch(msg:SignalBusMsg):
    lib = {'single':render_single,
           'list':render_list,
           'test':render_test}

    if msg.event_name in lib:
        func = lib[msg.event_name]
        func(msg.data)

subscribe('generator-funcs','render-bus',_dispatch)

def prepare_object(obj:RenderSignalObject)->dict:
    lib = {'role':"",
           'seq':0,
           'voice_path':"",
           'temper_config':[],
           'speech':""}

    vc_path = Config.inner_settings.by_name('voices_path').value
    voice = Clones.by_name(obj.voice)
    vc_path=Path(f'{vc_path}{voice.file_path}')
    lib['temper_config'] = voice.tempers.by_name(obj.temper).get_config()
    lib['voice_path'] =  str(vc_path)
    lib['role'] = obj.role
    lib['speech'] = obj.speech

    return lib

def render_single(line:list[RenderSignalObject])->bool:
    params = prepare_object(line[0])
    generate(**params)

def render_list(data:list[list[RenderSignalObject]])->bool:
    out = False
    for rl in data[0]:
        # print(rl)
        params = prepare_object(rl)
        generate_progress(**params)

def render_test(data:RenderSignalObject):
    pass


def generate(role:str,seq:int,voice_path:str,temper_config:list,speech:str):
    t = Thread(target=dummy_generate,args=[role,seq,voice_path,temper_config,speech])
    t.start()

def generate_progress(role:str,seq:int,voice_path:str,temper_config:list,speech:str):
    t = Thread(target=dummy_generate_prog, args=[role, seq, voice_path, temper_config, speech])
    t.start()

def dummy_generate_prog(role:str,seq:int,voice_path:str,temper_config:list,speech:str):
    sleep(randrange(0,4))
    emit('dialog-update-bus', msg = SignalBusMsg(event_name='update_progress',data=[seq]))
    # print(role," :: ",voice_path," :: ",temper_config," :: ",speech)

def dummy_generate(role:str,seq:int,voice_path:str,temper_config:list,speech:str):
    sleep(randrange(0,4))
    emit('dialog-event-bus',msg=SignalBusMsg(event_name='ShowInfo',data=['Render finished']))
