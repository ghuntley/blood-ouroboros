def enc(s):
 assert s.isascii() and s.endswith('\n')
 return "'"+s[:-1].replace("'","''")+"'\n"
wrap={'inca19':enc}
labels={'inca19':['Inca','Inca2 rank-one array expressions and folds / CPython WASI']}
controls=[('+/~5','10\n'),('2*3+~4','6 8 10 12\n'),(" @'abc','xy'",'yxcba\n'),('5#3 9','3 9 3 9 3\n')]
reject='1 2+3 4 5'
def register(reg):reg('inca19','python',['-B','/tools/ivy50619a/main.py'],controls,'github.com/luser-dr00g/inca/blob/master/README2.md')
