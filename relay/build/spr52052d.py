def zgr52(s):
 assert '\n' not in s
 return 'PROMPT "'+s.replace('"','""')+'"'
wrap={'zgr52':zgr52}
labels={'zgr52':['ZGRASS','Numeric assignments, named macros, SKIP and PROMPT / CPython WASI']}
controls=[('X=6\nY=X*7\nPROMPT Y','42'),('M=[PROMPT "a"\nPROMPT "b"]\nM\nM','abab'),('X=0\nX=X+1\nPROMPT X\nIF X<3,SKIP -2','123'),(zgr52('two "quotes"'),'two "quotes"')]
negative='PROMPT Unknown'
def register(reg):reg('zgr52','python',['-B','/tools/spr52052d/run.py'],controls,'en.wikipedia.org/wiki/GRASS_(programming_language)#Zgrass')
