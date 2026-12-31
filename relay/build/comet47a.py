import json
def fourdim(s):
 return 'ALERT('+json.dumps(s,ensure_ascii=False)+')\n'
wrap={'fourdim':fourdim}
labels={'fourdim':['4D','Independent 4D method subset / CPython WASI']}
def register(reg):
 reg('fourdim','python',['-B','/tools/comet47a/method.py'],[
 ('$word:="happy"\nALERT(Uppercase($word))','HAPPY'),
 ('$s:="PLANET"\nALERT(Lowercase($s)+" "+String(Length($s)))','planet 6'),
 ('$i:=6*7\nALERT("Answer "+String($i))','Answer 42'),
 (fourdim('a"b\\c\n'),'a"b\\c\n')],'rosettacode.org/wiki/Category:4D')
