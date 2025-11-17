import sqlite3
import os
from .sqlite_logic import QueryObject
from dataclasses import dataclass

BASEDIR = os.path.dirname(os.path.abspath(__file__))
dbloc = f'{BASEDIR}/main.db'



@dataclass(init=False)
class SqlAdapter:
    db_loc:str #path to db
    db_b:any
    db_c:any

    def __init__(self,loc:str)->None:
        self.db_loc = loc
        self.db_b = sqlite3.connect(self.db_loc, isolation_level=None)
        self.db_c = self.db_b.cursor()
        self._trans_list: dict = {'TEXT': str, 'INTEGER':int, 'REAL':float}

@dataclass
class SqlBase:

    def __post_init__(self):
        self._table = None

    def __post_db_creation__(self):
        pass

    def _create(self,key_vals:dict,js_fields=None)->int:
        return insert_data(self._table,key_vals,js_fields)

    def _keypairs(self, show_private:bool = False)->dict:
        outd = {}
        for k, v in self.__dict__.items():
            if k.find("__") == 0:
                pass
            elif k.find("_") == 0 and show_private:
                outd[k] = v
            else:
                outd[k] = v
        return outd

    def last_insert(self)->int:
        return ADAPTER.db_c.lastrowid

    def _save(self, kvals: dict, checkcol = "id"):
        update_data(self._table, kvals, checkcol)

    def _del(self,sid:int,chkcol:str = 'id'):
        delete_data(self._table,sid,chkcol)

    def from_db(self,keyvals:dict):
        for key,val in keyvals.items():
            if hasattr(self,key):
                setattr(self,key,val)
        self.__post_db_creation__()


    def reload(self,mid:int):
        qry = QueryObject(table=self._table,
                             search_column=['sid'],
                             search_column_value=[str(mid)])
        out = fetch_data(qry, True)
        self.from_db(out[0])

ADAPTER = SqlAdapter(dbloc)

def raw_sql(sql:str)->list:
    ptr = ADAPTER.db_c.execute(sql)
    tmp = ptr.fetchall()
    res = tmp
    return res

def fetch_data(qry: QueryObject, to_dict=False)->list|dict:
    ptr = ADAPTER.db_c.execute(qry.query)
    tmp = ptr.fetchall()
    res = tmp
    if to_dict:
        res = []
        cols = qry.columns
        if cols is None:
            cols = [n['label'] for n in col_defs(qry.table)]
        for row in tmp:
            tmp_d = {}
            for i,v in enumerate(row):
                lab = cols[i]
                tmp_d[lab] = v
            res.append(tmp_d)
    return res

def insert_data(table,key_vals:dict,js_fields:list = None)->int:
    js_data = []
    if js_fields is not  None and isinstance(js_fields,list):
        js_data = js_fields

    ins_txt = f'INSERT INTO {table} ('
    val_txt = f'VALUES('
    for k, v in key_vals.items():
        if k is not None and v is not None:
            ins = f"'{k}',"
            ins_txt += ins
            if type(v) == str and k not in js_data:
                v = v.replace('"',"'")
                val_txt += f'"{v}",'
                # print("NOT JS:: ",v)
            elif type(v) == str and k in js_data:
                val_txt += f"'{v}',"
                # print("IS  JS:: ",v)
            else:
                val_txt += f"{v},"
                # print("IS ELSE:: ",v)

    ins = ins_txt[:-1] + ")"
    val = val_txt[:-1] + ")"
    sql = ins + " " + val
    # print(sql)
    ptr = ADAPTER.db_c.execute(sql)
    lastid = ADAPTER.db_c.lastrowid
    res = ptr.fetchall()
    return lastid

def update_data(table: str, kvals: dict, checkcol = "id"):
    """
    Updates sets in database

    PARAMETERS:
        - table: str = name of the table
        - kvals: dict = dict containing the insert data in key(column name) - value
        - checkcol: str = column to check against, default = id

    RETURNS:
       -  None

    """
    txt=f"UPDATE {table} SET "
    vals=[]

    for k,v in kvals.items():
        if k != checkcol:
            tt="{} = ".format(k)
            txt +=tt
            vt="{} ,"
            if type(v)==str:
               txt +=f"'{v}',"
            else:
                txt += f"{v},"
    end='WHERE {}.{} = {}'.format(table,checkcol,kvals[checkcol])
    sql= txt[:-1]+" "+end
    # print(sql)
    res =ADAPTER.db_c.execute(sql)

def delete_data(table:str, sid:int,chkcol = 'id')->None:
    ptr = ADAPTER.db_c
    sql = f"DELETE FROM {table} WHERE {chkcol} = ?"
    print(sql)
    res = ptr.execute(sql,[sid])
    return res

def col_defs(table:str)->list:
    sql = f"PRAGMA table_info({table})"
    ptr = ADAPTER.db_c.execute(sql)
    tmp = ptr.fetchall()
    res = [{'label':x[1],'type':ADAPTER._trans_list[x[2]]} for x in tmp]
    return res

