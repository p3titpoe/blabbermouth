import torch
import torchaudio as ta
from chatterbox.tts import ChatterboxTTS

output_folder =" /mnt/data/Productions/Stories_from_the_pit/audio/scene_1/"


if torch.cuda.is_available():
    model = "cuda"
elif torch.backends.mps.is_available():
    model = "mps"
else:
    model = "cpu"

model = ChatterboxTTS.from_pretrained(device="cpu")

def generate(save_render:str,voice_path:str,temper_config:list,speech:str)->bool:
    out = False
    wav = model.generate(speech,
                         audio_prompt_path=voice_path,
                         cfg_weight= temper_config[0],
                         exaggeration= temper_config[1],
                         temperature= temper_config[2])
    # ta.save(f"test-english-{i}.wav", wav, model.sr)
    ta.save(save_render, wav, model.sr)
    out = True
    return out

def generate_altvoice(text:str, role:str ,seq:int):
    wav = model.generate(text,
                         audio_prompt_path="/mnt/data/Coding/Chatterbox/voice_clones/pitched_testshort.wav",
                         # audio_prompt_path="/mnt/data/Coding/Chatterbox/voice_clones/maverick.wav",
                         cfg_weight= 0.1 ,
                         exaggeration= 0.3 ,
                         temperature=0.7)
    # ta.save(f"test-english-{i}.wav", wav, model.sr)
    ta.save(f"{role}-{seq}.wav", wav, model.sr)


