from logic.datab.sqlite_adapt import SqlBase,QueryObject,fetch_data
from dataclasses import dataclass,field
from json import loads,dumps


@dataclass(init=False)
class ConfigSetting(SqlBase):
    _sid:int
    _name:str
    _section:str
    _value:bool|dict|int|float|list|str

    def __init__(self,sid:int,section:str,name:str,value:bool|dict|int|float|list|str):
        self._name = name
        self._value = value
        self._sid = sid
        self._section = section
        self._table = 'config'

    @property
    def name(self)->str:
        return self._name

    @property
    def sid(self)->int:
        return self._sid

    @property
    def section(self)->str:
        return self._section

    @property
    def value(self)->bool|dict|int|float|list|str:
        return self._value

    @value.setter
    def value(self, value):
        if type(value) is not type(self._value):
            exit(f"Config Value mismatch :: {self.name} with new value {value}")
        self._value = value

    def save(self):
        out = False
        fds = {"sid": self.sid,
               "section":self._section,
               "setting":{self.name:self.value}}
        print("FDS __ ::", fds)
        self._save(kvals=fds, checkcol='sid')
        out = True
        return out

@dataclass(init=False,repr=False)
class ConfigSection:
    _parent:any
    _section_name:str
    # _listnr:int = 0
    _reg:dict = field(init=False,default_factory=dict)

    def __init__(self,name:str,parent):
        self._section_name = name
        self._parent = parent
        self._reg = {}

    def __repr__(self)->str:
        txt = (f"ConfigSection( name = {self._section_name}, "
               f"members = {[v for k,v in self.members.items()]}")
        return txt

    @property
    def members(self)->dict:
        ids = [v for k,v in self._reg.items()]
        out ={self._parent._settings_shortcut[i].name:self._parent._settings_shortcut[i] for i in ids}
        return out

    @property
    def members_name(self)->list:
        return [x for x in self._reg.keys()]

    def add_setting(self,sett:ConfigSetting):
        if sett.name not in self._reg:
            self._reg[sett.name] = sett.sid

    def del_setting(self,name:str):
        if name in self._reg:
            del self._reg[name]




@dataclass
class ConfigModel:
    _sections:dict = field(init=False,default_factory=dict)
    _settings_shortcut:dict = field(init=False,default_factory=dict)


    @property
    def sections(self)->dict:
        return self._sections

    @property
    def sections_list(self)->list:
        return [s for s in self._sections]


    def __post_init__(self):
        cnt=0
        self._table = "config"
        qry = QueryObject(self._table)
        res = fetch_data(qry,to_dict=True)
        for setting in res:
            self.db_to_setting(setting)

    def db_to_setting(self,row):
        name,value = loads(row['setting'])
        cfg = ConfigSetting(row['sid'],row['section'],name,value)
        self._settings_shortcut[cfg.sid] = cfg
        if cfg.section not in self._sections:
            self._sections[cfg.section] = ConfigSection(cfg.section,self)
        self._sections[cfg.section].add_setting(self._settings_shortcut[cfg.sid])

    def save_section(self,section:str):
        if section in self._settings_shortcut:
            pass
            




Config:ConfigModel = ConfigModel()