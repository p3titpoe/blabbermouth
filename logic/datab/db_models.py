from logic.datab.sqlite_adapt import SqlBase,QueryObject,fetch_data
from dataclasses import dataclass,field
from json import loads,dumps

@dataclass
class BaseCharTreeModel:
    _reg:dict = field(init=False,default_factory=dict)

    def get(self,charname:str):
        return self._reg[charname]

    def add(self,charname:str,voicelonename:str)->None:
        if charname not in self._reg:
            self._reg[charname] = voicelonename

    def update(self,charname:str,voicelonename:str):
        self._reg[charname] = voicelonename

    def remove(self,charname:str):
        del self._reg[charname]

    def save(self)->str:
        out=dumps(self._reg)
        return out

    def from_db(self,jstring:str)->None:
        self._reg = loads(jstring)

@dataclass
class BaseScriptTreeModel:
    _reg:dict =field(init=False,default_factory=dict)
    _cntr:int = field(init=False,default=0)

    def add(self,charname:str,speech:str,position:int=0):
        if position == 0:
            position = len(self._reg)+1

        if position > 0:
            if position in self._reg:
                position = len(self._reg)+1
        self._reg[position] ={'char':charname,'speech':speech}

    def get(self ):
        pass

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

    def save(self):
        if self.sid is None:
            fds = {k:v for k,v in self._keypairs().items() if k not in ['sid','_table']}
            print("FDS ** ::",fds)

            self._create(fds)
        else:
            fds = {k:v for k,v in self._keypairs().items() if k not in ['_table']}
            print("FDS __ ::",fds)
            self._save(kvals=fds,checkcol='sid')

    def remove(self):
        self._del(self.sid,'sid')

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
    _tempers: dict = field(init=False, default_factory=dict)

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
        for x in data:
            if x['label'] not in self._tempers:
                vt = VoiceTemperModel()
                vt.from_db(x)
                self._tempers[x['label']] = vt
        # print(self._tempers)

    def __post_db_creation__(self):
        self._make_temper_lib()

    @property
    def tempers(self) -> list:
        """
        Returns the list of tempers related to this clone
        :return:
        """
        return [x for x in self._tempers.keys()]

    def tempers_get(self,label:str)->VoiceTemperModel:
        """
        Gets a temper by name:
        PARAMETERS:
            - label:str

        RETURNS:
            - VoiceTemperModel
        """
        return self._tempers[label]

    def tempers_add(self, label:str,cfg:float = 0.5, exa:float = 0.5, tmp:float = 0.7)->None:
        """
        Adds a temper and links (aka saves in db) it against the clone
        PARAMETERS:
            - label:str
            - cfg:float
            - exa:float
            - tmp:float

        RETURNS:
            - VoiceTemperModel
        """
        if label not in self._tempers:
            vb = VoiceTemperModel(voice_id=self.sid,label=label,cfg=cfg,exa=exa,tmp=tmp)
            vb.save()
            self._make_temper_lib()

    def tempers_del(self,label):
        tmper = self.tempers_get(label)
        tmper.remove()
        self._make_temper_lib()

    def save(self):
        if self.sid is None:
            fds = {k:v for k,v in self._keypairs().items() if k not in ['_table','_tempers']}
            self._create(fds)
        else:
            fds = {k:v for k,v in self._keypairs().items() if k not in ['_table','_tempers']}
            self._save(kvals=fds,checkcol='sid')

        for k, vb in self._tempers.items():
            vb.save()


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
    _characters:dict = None
    _script:dict = None







