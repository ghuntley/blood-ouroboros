"""Reserve the cheapest Mineso cell numbers for the frequent program symbols."""
import arc53835a as m
order=''.join(dict.fromkeys('6789ab\\cdef012345X'+m.order))
index={ord(c):i for i,c in enumerate(order[:5]+'•'+order[5:],1)}
wrap={}
labels={}
def register(reg):pass
import re,collections
def objc(p):
 program=m.objc(p)
 opening='NSString *s=@"'
 pre,sep,body=program.partition(opening)
 tokens,close,tail=body.partition('"')
 assert sep and close and tokens.count(m.D)==1 and '\\' not in tokens
 a,b=tokens.split(m.D)
 freq=collections.Counter(re.findall(r'.{12}',a))
 freq.update(re.findall(r'.{12}',b))
 rules=''
 for token,(word,count) in zip('[]{}<>+-*$~|!%^;:,?',freq.most_common(20)):
  if token in tokens or token in m.A or count<200:continue
  if a.count(word)+b.count(word)<200:continue
  a=a.replace(word,token);b=b.replace(word,token)
  rules+=';s=[s stringByReplacingOccurrencesOfString:@"'+token+'" withString:@"'+word+'"]'
 return pre+sep+a+m.D+b+close+rules+tail
