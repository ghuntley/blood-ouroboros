def encode(s):
 assert '"' not in s
 sep=next(c for c in '~|!^%?\x23' if c not in s)
 return sep+'@OUT "'+s+'"'+sep+'\n'
wrap={'spice32':encode}
labels={'spice32':['Spice','Slord6 array arithmetic, string output and jumps subset / CPython WASI']}
controls=[(';x;@MUL 6 7 x;OUT x;','42'),(';a;x;@PUT 0 a 9;GET 0 a x;OUT x;','9'),(';x;@ADD 0 0 x;OUT x;ADD x 1 x;SWI x 3 1;', '012'),(encode('ABC\nABC'),'ABC\nABC')]
bad=[';@ADD 1 2 x;', ';@OUT "bad;']
def register(reg):reg('spice32','python',['-B','/tools/spire48632b/main.py'],controls,'github.com/Slord6/Spice')
