from json import dumps
def snare(s):
 # Snare's replace takes the source as its final argument.
 if s.count(chr(92))<1024 or any(c in s for c in '%@&'):return dumps(s,ensure_ascii=False)+'\n'
 s=s.replace(chr(92)*2048,'%').replace(chr(92)*64,'@').replace(chr(92),'&')
 literal=dumps(s,ensure_ascii=False)
 for marker,text in (('%','@'*32),('@','&'*64),('&',chr(92))):
  literal='replace("'+marker+'",'+dumps(text)+','+literal+')'
 return literal+'\n' 
wrap={'snare':snare}
labels={'snare':['Snare','ramen/snare']}
def register(reg):
 reg('snare',"teamrustia",[],[('{"qty":7}.qty * 6', '42'), ('"Hi"', 'Hi'), ('"a\\nb"', 'a\nb')],'github.com/ramen/snare')
