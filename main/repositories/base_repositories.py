from contextlib import asynccontextmanager

class BaseRepositories:
    def __init__(self, pool,model,table):
        self.pool = pool
        self.model=model
        self.table=table
    @asynccontextmanager# خروجی ما کانتکش منیجره و ما باید مدیریتش کنیم / مدیریت توقف و ادامه رو انجام می‌ده.
    async def get_connection(self, conn=None):

        if conn is not None:
            yield conn

        else:
            async with self.pool.connection() as connection:
                yield connection # از یلد استفاده می‌کنیم چون می‌خوایم اتصال دیتابیس رو تحویل بگیریم، ازش استفاده کنیم و بعد از اتمام کار، اتصال رو درست آزاد کنیم. 

    async def fetchone(self, query, params=(), conn=None):
        async with self.get_connection(conn) as connection:
            async with connection.cursor() as cursor:
                await cursor.execute(query, params)
                return await cursor.fetchone()

    async def fetchall(self, query, params=(), conn=None):
        async with self.get_connection(conn) as connection:
            async with connection.cursor() as cursor:
                await cursor.execute(query, params)
                return await cursor.fetchall()
    async def commit(self, query, params=(), conn=None):
        if conn is not None:
            async with self.get_connection(conn) as connection:
                async with connection.cursor() as cursor:
                    await cursor.execute(query, params)
        else:
            async with self.pool.connection() as connection:
                async with connection.transaction():
                    async with connection.cursor() as cursor:
                        await cursor.execute(query, params)
    def row_to_model(self,row,cursor):
        if row is None:
            return None
        columns=[column.name for column in cursor.description] # اطلاعات ستون هایی ک کویری برگردونده رو در اختیارمون میزاره
        row_dict=dict(zip(columns,row))
        return self.model(**row_dict)
    
    async def fetchone_model(self, query, params=(), conn=None):
        async with self.get_connection(conn) as connection:
            async with connection.cursor() as cursor:
                await cursor.execute(query, params)
                row = await cursor.fetchone()
                return self.row_to_model(row, cursor)
    async def fetchall_model(self,query,params=(),conn=None):
        async with self.get_connection(conn)as connection:
            async with connection.cursor() as cursor:
                await cursor.execute(query,params)
                rows= await cursor.fetchall()
                return [self.row_to_model(row,cursor) for row in rows]
    async def get_table(self,conn=None):
        return await self.fetchall_model(
            f'''
            SELECT * FROM {self.table}
            
            ''',
            conn=conn
            )
    async def get_by_attribute(self,conditions,conn=None):
        if not conditions:
            return await self.get_table(conn)
        values=tuple(conditions.values())
<<<<<<< HEAD
        conditions=' AND '.join(f'{condition}=%s'for condition in conditions)
=======
        where_cluse=' AND '.join(f'{condition}=%s'for condition in conditions)
>>>>>>> origin/master
        return await self.fetchone_model(
            f'''
                SELECT * FROM {self.table} WHERE {where_cluse}
            ''',
        values,
        conn=conn
        )
    async def get_all_by_attribute(self,conditions:dict,conn=None):
        if not conditions:
            return await self.get_table(conn)
        values=tuple(conditions.values())
<<<<<<< HEAD
        conditions=' AND '.join(f'{condition}=%s'for condition in conditions)
=======
        where_cluse=' AND '.join(f'{condition}=%s'for condition in conditions)
>>>>>>> origin/master
        return await self.fetchall_model(
            f'''
                SELECT * FROM {self.table} WHERE {where_cluse}
            ''',
            values,
            conn=conn
        )
    async def update(self, attribute, value, data,conn=None):
        columns = ", ".join(f"{column} = %s" for column in data)
        values =  (value,)+tuple(data.values())
        return await self.commit(
            f'''
                UPDATE {self.table}
                SET {attribute} = %s #
                WHERE  {columns}

            '''
            , values,
            conn=conn
            )
        
    async def insert(self, data,attribute,conn=None):
        columns = ', '.join(data.keys())
        a = ', '.join(['%s'] * len(data))
        values = tuple(data.values())
        result=await self.fetchone(
             f'''
                INSERT INTO {self.table} ({columns})
                VALUES ({a})
                RETURNIND {attribute}
             '''
             , values,
             conn=conn
             )
<<<<<<< HEAD
=======
        return result[0]
>>>>>>> origin/master
    async def count(self,attribute,value,conn=None):
        result=await self.fetchone(
            f'''
                  SELECT COUNT(*) FROM {self.table} WHERE {attribute}=%s
            ''',
            (value,),
            conn=conn
        )
        return result[0]
    
    async def delete(self,data,conn=None):
        columns = " AND ".join(f"{column} = %s" for column in data)
        values = tuple(data.values())
        await self.commit(
            f'''
                DELETE FROM {self.table}
                WHERE {columns}
            ''',
            values,
            conn=conn
        )
        
<<<<<<< HEAD
    async def attribute_exists(self,attribute,value,conn=None):
        result= await self.fetchall(
            f'''
                SELECT {attribute} FROM {self.table} WHERE {attribute}=%s FOR UPDATE
            ''',
            (value,),
            conn=conn
=======
    
    async def attribute_exists(self, conditions: dict, conn=None):
        where_cluse = ' AND '.join(f"{attribute} = %s" for attribute in conditions)
        values = tuple(conditions.values())
        result = await self.fetchone(
        f'''
            SELECT 1 FROM {self.table}
            WHERE {where_cluse}
            FOR UPDATE
        ''',
        values,
        conn=conn
>>>>>>> origin/master
        )
        if result:
            return True
        return False
    
    # async def attribute_exists(self,attribute,value,conn=None):
    #     result= await self.fetchall(
    #         f'''
    #             SELEC {attribute} FROM {self.table} WHERE {attribute}=%s FOR UPDATE
    #         ''',
    #         (value,),
    #         conn=conn
    #     )
    #     if result:
    #         return True
    #     return False
    # ؟؟؟؟؟؟؟؟؟؟؟؟؟؟؟؟؟؟؟؟؟؟  ببین کجا استفاده کردی