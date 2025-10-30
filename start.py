from logic.datab import QueryObject,VoiceTemperModel,VoiceCloneModel
from logic.datab.sqlite_adapt import fetch_data
from logic.txt_extract import read_file,reconstruct_script,extract_chars

# from logic.converters import generate_altvoice,generate_narrator
# file = "/mnt/data/Productions/Stories_from_the_pit/exports/test.txt"
file = "/home/petrit/Nextcloud/Stories_from_the_pit/exports/test.txt"


qry = QueryObject(table='voice_clone',
                     search_column=['sid'],
                     search_column_value=[str(1)])
out = fetch_data(qry, True)
vc = VoiceCloneModel()
vc.from_db(out[0])
print(vc.__dict__)
# tempr = vc.tempers_get('narration')
# print(tempr)
# tempr.save()
# vc.tempers_add(label='test',cfg=0.2)
print(vc.tempers)
# vc.tempers_del(label='test')
# print(vc.tempers)


# print(vc.tempers)


