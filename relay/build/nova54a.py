import re
def encode(s):
 return ''.join(('WRITE EOL' if p=='\n' else 'WRITE (34)' if p=='"' else 'WRITE "'+p+'"')+'\n' for p in re.split('(["\n])',s) if p)
wrap={'dalis':encode}
labels={'dalis':['DALIS','Independent local arithmetic and control-flow subset / CPython WASI']}
t='A\\b"c\nd\n'
controls=[('LOOP h=65\nWRITE (h)\nREPEAT h=h+1 IF h<68\n','ABC'),('f=212\nc=(5/9)*(f-32)\nWRITE TEXT(c,1)+EOL\n','100.0\n'),('v=6\nIF (v>3) AND (v<7)\nWRITE "yes"\nOTHERWISE\nWRITE "no"\nEND\n','yes'),(encode(t),t)]
negative='LOOP n=1\nWRITE "unfinished"\n'
def register(reg):
 reg('dalis','python',['-B','/tools/nova54a/dalis.py'],controls,'esolangs.org/w/index.php?title=DALIS&oldid=97038')
