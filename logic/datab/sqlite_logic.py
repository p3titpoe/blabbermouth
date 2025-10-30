from dataclasses import dataclass,field
from enum import Enum
from json import loads,dumps

##Base Data Classes
@dataclass(repr=False)
class BaseData:
    """
        Basic obj class derived from dataclass

        Uses a custom __repr__ method. \n
        Built in serialization of the attributes, sorts out protected (__) and shows private(_) as normal attribute\n
        Can be initialized with a key-value dictionary for data-representation. Keys will be set as attribute for
        . accessing style.\n
        Built in save method for convenience

        PARAMETERS:
            - None

        RETURNS:
            - BaseData object

    """
    def __repr__(self):
        data = self.keypairs
        out = f'{self.__class__.__name__} ('
        for k, v in data.items():
            out += f'{k} = {v}, '
        out = out[:-2]
        out += f')'
        return out

    def _keypairs(self,show_private: bool = True) -> dict:
        """
            Creates a dict based on the inner .__dict__ by filtering out protected(__) attributes.

            Private attributes will be printed without capitalized (Default)
            Call __keypairs(show_private=False) to omit the private fields

            PARAMETERS:
                - show_private: Bool = if private fields should be shown.

            RETURNS:
                - dict = output of _keypairs
        """
        own_fields: dict = self.__dict__
        outd = {}
        for k, v in own_fields.items():
            f_name = k
            if k.find("__") == 0:
                pass
            else:
                if k.find("_") == 0 and show_private:
                    spl = k.split("_")
                    f_name = spl[-1]
                outd[f_name] = v
        return outd

    @property
    def keypairs(self ) -> dict:
        """
            sorts out protected (__) and shows private(_) as normal attribute from members

            PARAMETERS:
                 -None

            RETURNS:
                - dict = name:values of fields
        """
        return self._keypairs()

    def init_from_db(self, db_res: dict) -> None:
        """
            Initialize from a dictionnary
            Practical for on the fly datamodel creation or extension of attributes

            PARAMETERS:
                - db_res: dictionary - Dict with datamodel

            RETURNS:
                - None

        """
        for k, v in db_res.items():
            setattr(self, k, v)

    def save(self)->dict:
        """
            Convenience method for _keypairs

            .. warning::
                !!Might change in future!!

            PARAMETERS:
                - None

            RETURNS:
                - dict = _keypairs output

        """
        return self._keypairs()


@dataclass(repr=False)
class QueryObject(BaseData):
    """
        Simple SQLite SELECT query construction class.\n
        TODO Implement LEFT Join.

        .. note::
            __check_search now ouputs the operator

        .. tip::
            search_operator keys
                - "="      -> **= $search**
                - "LIKE"   -> **$search%**
                - "PRELIKE"-> **%$search**
                - "DLIKE"  -> **%$search%**
                - "NOTL"  -> NOT LIKE **$search%**
                - default == **"="**

        .. tip::
            order_modes keys
                - ASC
                - DESC

        PARAMETERS:
            - table: str = default= None
            - columns: list[str]| str  = default = None
            - search_column: list[str] | str | None = default = None
            - list[str] | str | None = default = None
            - search_operator: list[str] | str = default = "="
            - sql_function: list[str] | None = default = None
            - list[str] | None = default = None
            - order_by: str | None = default = None
            - order_mode: str = default='DESC'
            - limit: int | None = default = None

        RETURNS:
            - JT_Query object


        SIMPLE USAGE
        ------------

        .. code-block::text

            JT_Query("Foo").query

            -> SELECT * FROM Foo WHERE

            JT_Query(table="Foo", columns=["a","b","c"] ).query
            -> SELECT a,b,c FROM Foo WHERE 1

            JT_Query(table="Foo", columns=["a","b","c"], search_column="bar",search_column_value = 42).query
            -> SELECT a,b,c FROM Foo WHERE bar = 42


            JT_Query(
                    table="Foo",
                    sql_function = ["SUM(a)","MAX(b)"],
                    sql_function_as = ["total","maximum"]
                    search_column="bar",
                    search_column_value = 42,
                    search_operator = "=",
                    ).query
                -> SELECT SUM(a) as total ,MAX(a) as maximum FROM Foo WHERE bar=42


            JT_Query(
                    table="Foo",
                    columns="b",
                    search_column=["bar","fud"],
                    search_column_value = [42,2024),
                    search_operator = ["=","LIKE"],
                    order_by = "a",
                    order_mode = "ASC",
                    limit = [5,10]
                    ).query
                -> SELECT b FROM Foo WHERE bar=42 AND fud LIKE "2024%" ORDER BY a ASC LIMIT 5,10


            JT_Query(
                    table="Foo",
                    sql_function = "DISTINCT(a)",
                    sql_function_as = "aa",
                    columns="b",
                    search_column=["bar","fud"],
                    search_column_value = [42,2024),
                    search_operator = ["=","LIKE"],

                    order_by = "a",
                    order_mode = "DESC",
                    limit = 5
                    ).query
                -> SELECT DISTINCT(a) as aa,b FROM Foo WHERE bar=42 AND fud LIKE "2024%" ORDER BY a DESC LIMIT 0,5

    """
    #: Name of the table
    table: str | None = field(default=None)
    #: Columns to fetch. If > 1, use a list.
    columns: list[str] | None = field(default=None)
    #: Column(s) to to search in. If > 1, use a list.
    search_column: list[str] | str | None = field(default=None)
    #: Values for the search. If > 1, use a list. Values and columns will be matched by index
    search_column_value: list[str] | str | None = field(default=None)
    #: Operators to use. If > 1, use a list. Operators and searches will be matched by index
    search_operator: list[str] | str = field(default="=")
    #: Sqlfunction have to written as a string. If > 1, use a list.
    sql_function: list[str] | None = field(default=None)
    #: Aliases for sqlfunctions. If > 1, use a list. Aliases and functions will be matched by index
    sql_function_as: list[str] | None = field(default=None)
    #: Column to order by
    order_by: str | None = field(default=None)
    #: Either ASC or DESC. Default == DESC
    order_mode: str = field(default='DESC')
    #: Either int (end) or tuple(start, end)
    limit: int | None = field(default=None)

    def __check_sql_function(self,ssql:str)->str:
        if self.sql_function is not None:
            ssql = ''
            if isinstance(self.sql_function,str):
                self.sql_function = [self.sql_function]
                self.sql_function_as = [self.sql_function_as]

            for i, sq in enumerate(self.sql_function):
                ssql += f'{sq} '
                if self.sql_function_as is not None:
                    ssql += f'as {self.sql_function_as[i]},'
            ssql = ssql[:-1]
        return ssql

    def __check_columns(self,ssql:str)->str:
        if self.columns is not None:
            pre: str = f",{self.table}."
            if self.sql_function is None:
                ssql = f"{self.table}."
            else:
                ssql += pre
            ssql += f'{pre.join(self.columns) }'
        return ssql

    def __check_search(self)->str:
        sql = ""
        if self.search_column is not None:
            op_modes = {"=": "{}",
                        "LIKE": "'{}%'",
                        "DLIKE": "'%{}%'",
                        "PRELIKE": "'%{}'",
                        "NOT LIKE": "'%{}'",}
            tmp_oplist = []
            tmp_collist = []
            tmp_vallist = []
            if isinstance(self.search_column, str):
                tmp_oplist.append(self.search_operator)
                tmp_vallist.append(self.search_column_value)
                tmp_collist.append(self.search_column)

            if isinstance(self.search_column, list):
                tmp_oplist = self.search_operator
                tmp_vallist = self.search_column_value
                tmp_collist = self.search_column
            cnt = len(tmp_collist)
            sub = ""
            for i, col in enumerate(tmp_collist):
                op_trans = tmp_oplist[i]
                if i == 0:
                    sub = f'WHERE '
                else:
                    sub = f"AND "
                if op_trans != "=":
                    op_trans = "LIKE"
                sql += f'{sub}{self.table}.{col} {op_trans} {op_modes[tmp_oplist[i]].format(tmp_vallist[i])} '
            # if self.search_operator == 'LIKE':
            #     operator = f'LIKE "{self.search_column_value}%"'
            # sql += f'WHERE {self.table}.{self.search_column} {operator} '

        else:
            sql += f'Where 1 '
        return sql

    def __check_orderlimits(self) -> str:
        sql = ""
        if self.order_by is not None:
            sql += f'ORDER BY {self.table}.{self.order_by} {self.order_mode} '
        # else:
        #     sql += f'ORDER BY {self.table}.{self.columns[0]} {self.order_mode} '

        if self.limit is not None:
            start = 0
            end = 1
            if isinstance(self.limit,int):
                end = self.limit
            else:
                start = self.limit[0]
                end = self.limit[1]
            sql += f'LIMIT {start},{end}'

        return sql

    def __new_query_func(self):
        if self.table is None:
            raise AttributeError('Table is none')
        sql = f'SELECT '
        ssql = '*'
        ssql = self.__check_sql_function(ssql)
        ssql = self.__check_columns(ssql)
        sql += ssql
        sql += f' FROM {self.table} '
        sql += self.__check_search()
        sql += self.__check_orderlimits()
        return sql

    @property
    def query(self) -> str:
        """
            The computed query.

            PARAMETERS:
                - None

            RETURNS:
                - str = the computed query string

        """
        return self.__new_query_func()
