from logic.helpers import RenderSignalObject
from logic import signaling as sig
sig.new_signal('render-by-charname',{'settings':RenderSignalObject},"Render speeches by Charname")

from logic.db_models import QueryObject, TransformedScriptModel,VoiceCloneModel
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

def print_listing(sc:TransformedScriptModel):
    for k,v in sc.script.listing.items():
        # print(f"regnr: {k} --> {v.linenr} :: {v.speech}")
        print(f"regnr: {k} --> {v.linenr} ")

def test_extract():
    ff = read_file(file)
    rec = reconstruct_script(ff)
    ts = TransformedScriptModel()

    ts.from_txt(rec)
    # ts.script.remove(6)
    # print_listing(ts)
    # ts.script.move(6,4)
    # print_listing(ts)
    # ts.script.move(6,9)
    # print_listing(ts)
    # print(ts.script.export())

    ts.chars.update('Narrator','documentary_1')
    ts.chars.update('Possee-1','british_medieval')
    ts.chars.update('Possee-2','bad_guy_1')
    ts.chars.update('Venueguy','british_economist')
    ts.chars.update('Runner','documentary_2')

    ts.label = "187 meets 13-12 with Cops at the gates"
    # # print(ts.label)
    ts.save()
    # ts.render_by_char('Narrator')

def test_script_db():
    qry = QueryObject(table='transformed',
                      search_column=['sid'],
                      search_column_value=[str(5)]
                      )
    out = fetch_data(qry,to_dict=True)
    ts = TransformedScriptModel()
    ts.from_db(out[0])
    print(ts.script.export())

    # print_listing(ts)
# test_extract()
test_script_db()