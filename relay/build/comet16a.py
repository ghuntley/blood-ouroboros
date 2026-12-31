import re
def encode(t):
    body=re.sub(r'[^ -!#-\[\]-~]',lambda m:''.join('\\x%02x'%x for x in m[0].encode()),t)
    return 'def main():\n    x = text("'+body+'")\n    return(x:bytes)\n'
wrap={'serpent':encode}
labels={'serpent':['Serpent','Independent Serpent contract subset, decoded byte returns / CPython WASI']}
controls=[
 ('def main():\n    a = text("abc")\n    setch(a,1,getch(a,0)+2)\n    return(a:bytes)\n','acc'),
 ('def main():\n    a = text("abcd")\n    i = 0\n    while i < len(a):\n        setch(a,i,65+i)\n        i += 1\n    return(a:str)\n','ABCD'),
 ('def main():\n    x = text("xx")\n    if 7*6 == 42:\n        setch(x,0,65)\n    return(x, chars=1)\n','A'),
 (encode('foo\n"\\\t'),'foo\n"\\\t')]
def register(reg):reg('serpent','python',['-B','/tools/comet16a/serpent.py'],controls,'github.com/ethereum/serpent/tree/d460382f56003b9d56bafafe930f8b606d4b039f')
