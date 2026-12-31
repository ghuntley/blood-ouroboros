import json
def encode(s):
    return '{'+json.dumps(s,ensure_ascii=False)+'}[0]\n'
wrap={'ognl':encode}
labels={'ognl':['OGNL','Local OGNL navigation and collection subset / CPython WASI']}
controls=[
 ('#v={2,4,6,8}, #v.{? #this > 4}.{#this * 7}[0]','42'),
 ('#{"a":{3,4,5},"b":8}.a.size','3'),
 ('{5,4,3,2,1}.{$ #this > 2}[0]','3'),
 ('{#{"x":1},#{"x":9}}.{#this.x}[1]','9'),
 (encode('A"b\\c\n'),'A"b\\c\n')]
def register(reg):
 reg('ognl','python',['-B','/tools/atlas27b.py'],controls,'commons.apache.org/dormant/commons-ognl/language-guide.html')
