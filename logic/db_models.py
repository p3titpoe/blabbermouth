from logic.datab.sqlite_adapt import SqlBase,QueryObject,fetch_data
from logic.config import Config
from dataclasses import dataclass,field
from json import loads,dumps

@dataclass
class ConfigModel(SqlBase):
    def __post_init__(self):
        self._table = "voice_temper"

@dataclass
class VoiceTemperModel(SqlBase):
    sid:int = None
    voice_id:int = None
    label:str = None
    cfg:float = None
    exa:float = None
    tmp:float = None

    def __post_init__(self):
        self._table = "voice_temper"

    def refresh(self):
        self.reload(self.sid)

    def save(self)->int:
        b = 0
        if self.sid is None:
            fds = {k:v for k,v in self._keypairs().items() if k not in ['sid','_table']}
            print("FDS ** ::",fds)
            out = self._create(fds)
            b=out
            print("SAVE ::: ",out)
            # self.reload(out)

        else:
            fds = {k:v for k,v in self._keypairs().items() if k not in ['_table']}
            print("FDS __ ::",fds)
            self._save(kvals=fds,checkcol='sid')
            b = self.sid

        return b

    def remove(self):
        print("VT:::REMOVE::",self.sid)
        self._del(self.sid,'sid')

@dataclass
class  TemperLibrary:
    cloneid:int = None
    _tmpr_lib:dict = field(init=False,default_factory=dict)

    def __post_init__(self):
        self._columns = ['label', 'cfg', 'exa', 'tmp']
        self._defaults = ['daname', 0.2, 0.4, 0.7]

    @property
    def tmprs(self) ->list[VoiceTemperModel]:
        return [self._tmpr_lib[x] for x in self._tmpr_lib.keys()]

    @property
    def tempers(self)->list[str]:
        return [x for x in self._tmpr_lib.keys()]

    def from_db(self,tmpr_list):
        for t in tmpr_list:
            if t['label'] not in self._tmpr_lib:
                self._tmpr_lib[t['label']] = VoiceTemperModel(**t)

    def add(self,vt:VoiceTemperModel, save:bool = False, new:bool = False) -> bool:
        out = False
        if vt.label not in self._tmpr_lib:
            if vt.voice_id is None:
                vt.voice_id = self.cloneid
            self._tmpr_lib[vt.label] = vt
            out = True
        return out


    def by_name(self,name:str)->VoiceTemperModel:
        return self._tmpr_lib[name]



    def remove(self,name:str):
        if name in self._tmpr_lib:
            vt:VoiceTemperModel = self._tmpr_lib[name]
            if vt.sid is not None:
                vt.remove()

            del self._tmpr_lib[name]

@dataclass
class VoiceCloneModel(SqlBase):
    """
        Represents the complete voice model including tempers.
        Has

        RETURNS:
            - VoiceCloneModel
    """
    sid:int = None
    name:str = None
    lang:str = None
    descr:str = None
    file_path:str = None
    _tempers: TemperLibrary = field(init=False, default_factory=TemperLibrary)

    def __post_init__(self):
        self._table = "voice_clone"
        if self.sid is not None:
            self._make_temper_lib()

    def _make_temper_lib(self):
        qry = QueryObject( table="voice_temper",
                              search_column=['voice_id'],
                              search_column_value=[str(self.sid)]
                             )
        data = fetch_data(qry,True)
        self._tempers.cloneid = self.sid
        self._tempers.from_db(data)

    def __post_db_creation__(self):
        self._make_temper_lib()

    @property
    def tempers(self) -> TemperLibrary:
        """
        Returns the list of tempers related to this clone
        :return:
        """
        return self._tempers

    def save(self):
        if self.sid is None:
            fds = {k:v for k,v in self._keypairs().items() if k not in ['_table','_tempers']}
            self._create(fds)
        else:
            fds = {k:v for k,v in self._keypairs().items() if k not in ['_table','_tempers']}
            print("VC :: ",fds)
            self._save(kvals=fds,checkcol='sid')

        for vb in self._tempers.tmprs:
            vb.save()

    def remove(self):
        self._del(sid=self.sid,chkcol='sid')

@dataclass
class ScriptLineModel:
    linenr:int = None
    char:str = ""
    temper:str = ""
    speech:str = ""

    def check_speech_len(self) -> bool:
        out = False
        if len(self.speech) <= 1000:
            out = True
        return out

    def sanitize_speech(self,reverse:bool = False)->str:
        if not reverse:
           sp = self.speech.replace("'","*|*")
        else:
           sp = self.speech.replace("*|*","'")

        return sp

    def from_db(self,kyval:dict):
        for key,val in kyval.items():
            if hasattr(self,key):
                setattr(self,key,val)

        self.speech = self.sanitize_speech(True)

    def save(self)->str:
        return dumps({'linenr':self.linenr,'char':self.char,'temper':self.temper,'speech':self.sanitize_speech()})

@dataclass
class BaseCharTreeModel:
    _reg:dict = field(init=False,default_factory=dict)

    @property
    def chars(self)->dict:
        return self._reg

    @property
    def roles(self)->list:
        return [x for x in self._reg]

    def get(self,charname:str):
        return self._reg[charname]

    def add(self,charname:str,voicelonename:str = "")->None:
        if charname not in self._reg:
            self._reg[charname] = voicelonename

    def update(self,charname:str,voicelonename:str):
        self._reg[charname] = voicelonename

    def remove(self,charname:str):
        del self._reg[charname]

    def save(self)->str:
        out={k:v for k,v in self._reg.items()}
        return dumps(out)

    def from_db(self,jstring:str)->None:
        self._reg = loads(jstring)

@dataclass
class BaseScriptTreeModel:
    _reg:dict =field(init=False,default_factory=dict)
    _cntr:int = field(init=False,default=0)

    @property
    def listing(self):
        return self._reg

    def clear_registry(self):
        self._reg ={}

    def add(self,line:ScriptLineModel):
            position = len(self._reg)+1
            line.linenr = position
            # print(line)
            self._reg[position] = line

    def update(self,position:int,line:ScriptLineModel):
        self._reg[position] = line

    def remove(self,position:int):
        tmp = {}
        cnt = 1
        for k in self._reg:
            if k != position:
                ll = self._reg[k]
                ll.linenr = cnt
                tmp[cnt] = ll
                cnt += 1
        self._reg = tmp

    def get(self,position:int ):
        return self._reg[position]

    def _move_up(self,old_pos:int,new_pos:int):
        tmp = {}
        cnt = 1
        for i in range(1, len(self._reg) + 1):
            if i < new_pos:
                tmp[i] = self._reg[cnt]
            elif i == new_pos:
                cnt = i-1
                tmp[new_pos] = self._reg[old_pos]
            elif i == new_pos+1:
                tmp[i] = self._reg[cnt]
            elif i == old_pos:
                cnt = i
                tmp[i] = self._reg[i-1]
            else:
                if cnt <= len(self._reg):
                    tmp[i] = self._reg[cnt]

            tmp[i].linenr = i
            cnt += 1

        self._reg = tmp

    def _move_down(self,old_pos:int,new_pos:int):
        tmp = {}
        cnt = 1
        for i in range(1,len(self._reg)+1):
            if i < old_pos:
                tmp[i] = self._reg[cnt]
            elif i == old_pos:
                cnt += 1
                tmp[old_pos] = self._reg[cnt]
            elif i == new_pos:
                cnt -= 1
                tmp[new_pos] = self._reg[old_pos]
            else:
                tmp[i] = self._reg[cnt]

            tmp[i].linenr = i
            cnt +=1

        self._reg = tmp

    def move(self,old_pos:int, new_pos:int):
        moves = {-1:self._move_up,
                 1:self._move_down}
        direction = -1 if old_pos > new_pos else 1
        func = moves[direction]
        func(old_pos,new_pos)

    def speech_by_char(self,charname:str)->list:
        # print(self._reg)
        return [v for k,v in self._reg.items() if v.char == charname]

    def export(self)->str:
        out = ""
        for k,v in self._reg.items():
            out += f"::{v.char}::{v.temper}\n"
            out += v.speech
            out += "\n"
        return out

    def save(self)-> str:
        script = [v.save() for k,v in self._reg.items()]
        out = ",".join(script)
        return f'[{out}]'

def make_clones()->dict:
    qry = QueryObject(table='voice_clone')
    out = fetch_data(qry, True)
    # print(out)
    dd = {}
    for c in out:
        vc = VoiceCloneModel()
        vc.from_db(c)
        dd[vc.name] = vc
    return dd

@dataclass
class TransformedScriptModel(SqlBase):
    """
        Represents the transformed script from .txt script that's been imported and sectioned into the different
        narrators and their respective speeches

        FIELDS:
            - sid: int -> dtabase id from the script
            - _characters: dict -> contains the character(script) and voice clone keypair
            - _characters: dict -> contains the character(script) and voice clone keypair

        PARAMETERS:
            - None


        RETURNS:
            - BaseData object

    """
    sid:int = None
    label:str = None
    autoload:bool = True
    _chars:BaseCharTreeModel = field(init=False,default_factory=BaseCharTreeModel)
    _script:BaseScriptTreeModel = field(init=False,default_factory=BaseScriptTreeModel)

    def __post_init__(self):
        self._table = "transformed"
        last_sc = Config.inner_settings.by_name('last_script').value
        if Config.sections['views'].by_name('reload_last_script').value and last_sc != 0 and self.autoload:
            self.sid = last_sc
            self.reload(self.sid)

    @property
    def script(self):
        return self._script

    @property
    def chars(self):
        return self._chars

    def switch_script(self,sid:int):
        print("MODEL_SWITCH",sid)
        self.sid = sid
        self.reload(self.sid)

    def from_db(self,keyvals:dict):
        for key,val in keyvals.items():
            if key == 'chars':
                # print("CHARVAL :::: ",val)
                self._chars.from_db(val)
            elif key == 'script':
                # print("SCRIPTVAL :::: ", val)
                jst:list = loads(val)
                self._script.clear_registry()
                for v in jst:
                    line = ScriptLineModel()
                    line.from_db(v)
                    self._script.add(line)
            else:
                if hasattr(self,key):
                    # print(key)
                    setattr(self,key,val)

    def from_txt(self,script:dict):
        for k,v in script.items():
            line = ScriptLineModel()
            line.from_db(v)
            self._script.add(line)
            self._chars.add(v['char'])

    def save(self)->bool:
        fds = {'chars': self._chars.save(),
               'script':self._script.save()}
        label = "description needed"
        if self.label is not None:
            label = self.label
        fds['label'] = label
        out = False
        if self.sid is None:
            # print("FDS ** ::",fds)
            self._create(fds,['chars','script'])
            out = True
        else:
            fds['sid'] = self.sid
            # print("FDS __ ::",fds)
            self._save(kvals=fds,checkcol='sid')
            out = True
        return out

    def render(self,line:ScriptLineModel):
        pass

    def render_by_char(self,name:str):
        speech_by_tmprs = {}
        speeches = self.script.speech_by_char(name)
        for l in speeches:
            if l.temper not in speech_by_tmprs:
                speech_by_tmprs[l.temper] = []
            speech_by_tmprs[l.temper].append(l.speech)
        print(speech_by_tmprs)

def get_script_list()->dict:
    qry = QueryObject(table='transformed',columns=["sid,label"])
    res = fetch_data(qry)
    out={}
    for r in res:
        out[r[0]] = r[1]
    return out

@dataclass
class Clonelib:
    _clones:dict = field(init=False,default_factory=dict)

    def __post_init__(self):
        self._clones = make_clones()

    @property
    def clones(self)->dict:
        return self._clones

    @property
    def clones_list(self)->list:
        return [x for x in self._clones]

    def add_clone(self, vc:VoiceCloneModel):
        if vc.name not in self.clones_list:
            vc.save()
            self._clones = make_clones()

    def delete_clone(self,name:str):
        vc:VoiceCloneModel = self._clones[name]
        for t in vc.tempers.tempers:
            vt = vc.tempers.by_name(t)
            vt.remove()
        self._clones[name].remove()
        del self._clones[name]

    def by_name(self,name:str)->VoiceCloneModel:
        out = None
        if name in self.clones.keys():
            out = self.clones[name]
        return out

    def temper_by_name(self,name:str)->list:
        out = None
        if name in self.clones.keys():
            out = self.clones[name].tempers.tempers
        return out

Clones = Clonelib()


