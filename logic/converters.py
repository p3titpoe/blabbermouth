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
# for  i,x in enumerate(text):
# def generate_narrator(text:str,role:str,seq:int):
#     wav = model.generate(text,
#                          audio_prompt_path="/home/petrit/Code/voice_generator/voice_clones/bad_guy_1.wav",
#                          # audio_prompt_path="/mnt/data/Coding/Chatterbox/voice_clones/pitched_testshort.wav",
#                          cfg_weight= 0.1 ,
#                          exaggeration= 0.3 ,
#                          temperature=0.55)
#     # ta.save(f"test-english-{i}.wav", wav, model.sr)
#     ta.save(f"{role}-{seq}.wav", wav, model.sr)
def generate_narrator(text:str,role:str,seq:int):
    wav = model.generate(text,
                         audio_prompt_path="/home/petrit/Code/voice_generator/voice_clones/british_economist.wav",
                         # audio_prompt_path="/mnt/data/Coding/Chatterbox/voice_clones/pitched_testshort.wav",
                         cfg_weight= 0.1,
                         exaggeration= 0.3 ,
                         temperature= 0.7)
    # ta.save(f"test-english-{i}.wav", wav, model.sr)
    ta.save(f"{role}-{seq}.wav", wav, model.sr)


def generate_altvoice(text:str, role:str ,seq:int):
    wav = model.generate(text,
                         audio_prompt_path="/mnt/data/Coding/Chatterbox/voice_clones/pitched_testshort.wav",
                         # audio_prompt_path="/mnt/data/Coding/Chatterbox/voice_clones/maverick.wav",
                         cfg_weight= 0.1 ,
                         exaggeration= 0.3 ,
                         temperature=0.7)
    # ta.save(f"test-english-{i}.wav", wav, model.sr)
    ta.save(f"{role}-{seq}.wav", wav, model.sr)


