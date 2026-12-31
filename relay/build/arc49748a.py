import json
def emit(s):
 assert s.endswith('\n')
 return 'WITH MEMBER [Measures].[Text] AS "' + s[:-1].replace('"','""') + '" SELECT {[Measures].[Text]} ON COLUMNS FROM [Local]\n'
wrap={'mdx48':emit}
labels={'mdx48':['MultiDimensional eXpressions','Measures query, computed members and scalar operators subset / QuickJS']}
def register(reg):
 reg('mdx48','qjs',['--std','--script','/tools/arc49748a.js'],controls,'learn.microsoft.com/en-us/sql/mdx/using-scalar-expressions?view=sql-server-ver17')
controls=[('WITH MEMBER [Measures].[R] AS 7*6 SELECT {[Measures].[R]} ON COLUMNS FROM [Local]', '42\n'), ('WITH MEMBER [Measures].[R] AS IIf(4>6,"bad","good") SELECT {[Measures].[R]} ON COLUMNS FROM [Local]', 'good\n'), ('WITH MEMBER [Measures].[A] AS 10 MEMBER [Measures].[B] AS [Measures].[A]*3 SELECT {[Measures].[A],[Measures].[B]} ON COLUMNS FROM [Local]', '10\t30\n')]
negative='WITH MEMBER [Measures].[R] AS [Measures].[Z] SELECT {[Measures].[R]} ON COLUMNS FROM [Local]'
