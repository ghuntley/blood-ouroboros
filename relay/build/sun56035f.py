"""Compact repeated fragments of the BALSA string in the AutoHotkey producer."""
from collections import Counter
wrap={}
labels={}
def register(reg):pass
def ahk(s):
 from sun56041c import D,digits
 q=lambda t:'"'+t.replace(chr(96),chr(96)*2).replace('"',chr(96)+'"')+'"'
 a,b=s.split(D)
 term=q(D)
 for c in digits:term='StrReplace('+term+', '+q(c)+', '+q('P'+c)+')'
 def emit(t):
  rules=[]
  for n,mark in zip([32,32,8,8],['~','#','%','?']):
   assert mark not in s
   items=Counter(t[i:i+n] for i in range(0,len(t)-n+1,n))
   if not items:break
   phrase,count=items.most_common(1)[0]
   if count*(n-1)<10000:continue
   t=t.replace(phrase,mark);rules.append((mark,phrase))
  expr=q(t)
  for mark,phrase in rules[::-1]:
   expr='StrReplace('+expr+', '+q(mark)+', '+q(phrase)+')'
  return expr
 return 'FileAppend('+emit(a)+' . '+term+' . '+emit(b)+', "*")\n'
