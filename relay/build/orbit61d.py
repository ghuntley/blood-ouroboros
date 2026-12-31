def encode(s):
 assert '〙〙〙' not in s
 return '说〘〘〘'+s+'〙〙〙\n'
wrap={'lingualucis':encode}
labels={'lingualucis':['Lingua Lucis','Independent mathematical glyph subset / CPython WASI']}
t='a[b"c]\\\n'
controls=[('说Σ[1,2,3,4]','10'),('说Π[2,3,7]','42'),('说Ł「abcd」;说ƒ८','421'),('说(Σ[2,3])²','25'),(encode(t),t)]
def register(reg):
 reg('lingualucis','python',['-B','/tools/orbit61d/lingualucis.py'],controls,'esolangs.org/w/index.php?title=Lingua_Lucis&oldid=194075')
