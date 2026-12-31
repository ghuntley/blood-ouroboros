import goteamea
from goteaml import line
def jispjson(s):return goteamea.jispjson(s).replace("'",chr(92)+'u0027')
def program(t,calc=''):
 return """       COPY    PARMS
BEGIN  INIT    ,
       ISTACK  ,
"""+calc+"""       STPRNT  RET,PRBLK,TXT
       ENDEX   ZERO
RET    DESCR   0,0,0
ZERO   DESCR   0,0,0
TXT    STRING  '"""+t+"""'
PRBLK  DESCR   PRUNIT-DESCR,0,0
PRUNIT DESCR   UNITO,0,0
       DESCR   PRFMT,0,0
PRFMT  DESCR   PRFMT,TTL+STTL,10
       DESCR   0,0,0
       DESCR   0,0,0
       DESCR   0,0,0
       FORMAT  '(1X,132A1)'
STACK  DESCR   0,0,0
       ARRAY   63
       END
"""
def sil(s):
 t=line(s)
 assert "'" not in t and chr(10) not in t and t.isascii()
 return program(t)
def arithmetic():
 return program('',"""       SETAC   XCL,6
       SETAC   YCL,7
       MULT    ZCL,XCL,YCL
       INTSPC  TXT,ZCL
""").replace("TXT    STRING  ''","""XCL    DESCR   0,0,0
YCL    DESCR   0,0,0
ZCL    DESCR   0,0,0
TXT    SPEC    ,""")
wrap={'sil':sil}
labels={'sil':['SIL (SNOBOL Implementation Language)','mdhender/sil']}
def register(reg):
 reg('sil','goteamefsil',[],[(arithmetic(),'42\n'),(sil('abc\n'),'abc\n')],'github.com/mdhender/sil')
