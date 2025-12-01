from logic.datab.sqlite_adapt import SqlBase,QueryObject,fetch_data
from dataclasses import dataclass,field
from json import loads,dumps


@dataclass
class ConfigSetting(SqlBase):
    _sid:int|None = None
    _name:str|None = None
    _section:str|None = None
    _oftype:str|None = None
    _value:bool|int|float|list|str|dict|None = None
    _option:str|None = None

    def __post_init__(self):
        self._table = 'config'
        self._type_trans = self._make_translib()


    def _make_translib(self)->dict:
        out = {'str': str,
             'list': list,
             'bool': bool,
             'int': int,
             'dict': dict,
             'float': float
             }
        return out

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
    def value(self)->bool|int|float|list|str:
        return self._value

    @value.setter
    def value(self, value):
        if type(value) is not self._type_trans[self._oftype]:
            exit(f"Config Value mismatch :: {self.name} with new value {value}")
        self._value = value

    @property
    def option(self)->str:
        return self._option

    @option.setter
    def option(self,value:str):
        if isinstance(value,str):
            self._option = value

    @property
    def oftype(self)->bool|int|float|list|str|dict:
        return self._type_trans[self._oftype]

    def save(self):
        out = False
        valsett = [self._oftype,self.value]
        fds = {"sid": self.sid,
               "section":self._section,
               "name":self.name,
               "value":dumps(valsett),
               "option":self.option
               }
        # print("FDS __ ::", fds)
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

    @property
    def name(self)->str:
        return self._section_name

    def by_name(self,name:str)->ConfigSetting|None:
        if name in self._reg:
            idx = self._reg[name]
            return self._parent._settings_shortcut[idx]

    def add_setting(self,sett:ConfigSetting):
        if sett.name not in self._reg:
            self._reg[sett.name] = sett.sid

    def del_setting(self,name:str):
        if name in self._reg:
            del self._reg[name]

    def save_settings(self):
        for k,sett in self.members.items():
            sett.save()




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

    @property
    def inner_settings(self)->ConfigSection:
        return self._sections['inner']

    def by_name(self,name:str)->ConfigSection:
        return self._sections[name]

    def __post_init__(self):
        cnt=0
        self._table = "config"
        qry = QueryObject(self._table)
        res = fetch_data(qry,to_dict=True)
        for setting in res:
            self.db_to_setting(setting)

    def db_to_setting(self,row):
        trans_row = {f"_{k}":v for k,v in row.items() if k != 'value'}
        trans_row['_oftype'],trans_row['_value'] = loads(row['value'])
        cfg = ConfigSetting(**trans_row)
        # cfg.from_db(trans_row)
        # cfg = ConfigSetting(row['sid'],row['section'],row['name'],value,row['option'],oftype)
        self._settings_shortcut[cfg.sid] = cfg
        if cfg.section not in self._sections:
            self._sections[cfg.section] = ConfigSection(cfg.section,self)
        self._sections[cfg.section].add_setting(self._settings_shortcut[cfg.sid])

    def save_section(self,section:str):
        if section in self._sections:
            self._sections[section].save_settings()


Config:ConfigModel = ConfigModel()