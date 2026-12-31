import re
def emit(s):
 assert s.endswith('\n') and s.isascii()
 parts=re.findall(r"""[^'"\\\x00-\x1f]+|.""",s[:-1],re.S)
 def literal(x):
    if len(x)==1 and (ord(x)<32 or x in "'\"\\"):return f'asciichar({ord(x)})'
    return "'"+x+"'"
 exp=' $ '.join(map(literal,parts)) or "''"
 return '<MvASSIGN NAME="g.message" VALUE="{ '+exp+' }"><MvEVAL EXPR="{ g.message }">\n'
labels={'mivascript':['MIVA Script','Independent Miva Script scalar template interpreter / CPython WASI']}
wrap={'mivascript':emit}
controls=[
 ('<MvASSIGN NAME="g.x" VALUE="red"><MvEVAL EXPR="{ toupper(g.x) }">','RED'),
 ('<MvASSIGN NAME="g.i" VALUE="{ 1 }"><MvWHILE EXPR="{ g.i LT 4 }"><MvEVAL EXPR="{ g.i }"><MvASSIGN NAME="g.i" VALUE="{ g.i + 1 }"></MvWHILE>','123'),
 ('<MvIF EXPR="{ 3 GT 1 }"><MvEVAL EXPR="{ 7 * 6 }"></MvIF>','42'),
 ('<MvEVAL EXPR="{ asciichar(65) $ asciichar(66) }">','AB'),
 (emit("It's a \"test\"\nL2\\z\n"),"It's a \"test\"\nL2\\z\n")]
def register(reg):reg('mivascript','python',['-B','/tools/nova14d/miva.py'],controls,'www.mivascript.com/item/mivascript-tags/MvASSIGN.html')
