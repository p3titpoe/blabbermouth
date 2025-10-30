from logic.datab import QueryObject,VoiceTemperModel,VoiceCloneModel,TransformedScriptModel
from logic.datab.sqlite_adapt import fetch_data
from logic.txt_extract import read_file,reconstruct_script,extract_chars

# from logic.converters import generate_altvoice,generate_narrator
# file = "/mnt/data/Productions/Stories_from_the_pit/exports/test.txt"
file = "/home/petrit/Nextcloud/Stories_from_the_pit/exports/test.txt"


def test_db():
    qry = QueryObject(table='voice_clone',
                         search_column=['sid'],
                         search_column_value=[str(1)])
    out = fetch_data(qry, True)
    vc = VoiceCloneModel()
    vc.from_db(out[0])
    print(vc.__dict__)
    print(vc.tempers)

def test_extract():
    ff = read_file(file)
    rec = reconstruct_script(ff)
    # for r,v in rec.items():
    #     print(v)
    ts = TransformedScriptModel()
    ts.from_txt(rec)

    ts.chars.update('Narrator','documentary_1')
    ts.chars.update('Possee-1','british_medieval')
    ts.chars.update('Possee-2','bad_guy_1')
    ts.chars.update('Venueguy','british_economist')
    ts.chars.update('Runner','documentary_2')

    ts.label = "Blablabla"
    # print(ts.label)
    # ts.save()
    ts.render_by_char('Runner')

test_extract()