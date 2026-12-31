def tsql(s):
 assert s.isascii() and s.endswith('\n')
 return "DECLARE @relay varchar(max) = '"+s[:-1].replace("'","''")+"'; SELECT @relay;\n"
wrap={'tsql':tsql}
labels={'tsql':['TSQL','Transact-SQL scalar batch subset on QuickJS']}
def register(reg):
 reg('tsql','qjs',['--std','--script','/tools/atlas55a.js'],[
 ("DECLARE @i int = 7; SET @i = @i * 5 + 7; SELECT @i;",'42\n'),
 ("DECLARE @s varchar(max) = 'aBc'; SELECT REVERSE(UPPER(@s)); SELECT LEN(@s+'  ');",'CBA\n3\n'),
 ("SELECT REPLACE('x''y', CHAR(39),'-');",'x-y\n')],'learn.microsoft.com/en-us/sql/t-sql/language-elements/declare-local-variable-transact-sql')
