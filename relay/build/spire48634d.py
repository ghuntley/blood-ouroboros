import json
def encode(s):return '#0($1'+json.dumps(s,ensure_ascii=False)+'#0)\n'
wrap={'lice':encode}
labels={'lice':['LICE','Prefix integer and array expressions with lazy branches / CPython WASI']}
controls=[('#0(.1#7($1*.1#6#0))','42'),('#0(,1@{#65}"B"($1[=! ,1 #0 #65],1"err"#0))','AB'),(encode('a"\nb'),'a"\nb')]
negative='#0($1/#3#0#0)'
def register(reg):reg('lice','python',['-B','/tools/spire48634d/run.py'],controls,'esolangs.org/w/index.php?title=LICE&oldid=10893')
