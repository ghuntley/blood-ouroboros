def curl(s):
 tag='raw'
 while '"'+tag+'|' in s:tag+='x'
 return '{value let msg = |'+tag+'"'+s+'"'+tag+'| msg}\n'
wrap={'curl':curl}
labels={'curl':['Curl','Curl value expressions / CPython WASI']}
def register(reg):
 reg('curl','python',['-B','/tools/nova24a.py'],[('{value let x = 6 set x = x * 7 x}','42'),('{value let current-floor = 13 set current-floor = current-floor + 1 current-floor}','14'),('{value let a = 6 {value let a = 2 a * 4} a - 1}','5'),('{value |a"quoted "| text"a|}','quoted "| text')],'www.curlap.com/support/developers/curl/docs/rte/latest/en/docs/en/dguide/basic-syntax.html')
