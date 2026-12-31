import re
def encode(s):
 return 'v '+(' + '.join('A '+str(ord(k)) if k in ('"', '\r','\n') else '"'+k+'"' for k in re.split(r'(["\r\n])',s) if k) or '""')+'\n'
wrap={'hspsngiee':encode}
labels={'hspsngiee':["Here's Some Predefined Stuff. Now Go Invent Everything Else",'Independent built-ins and typed expressions subset / CPython WASI']}
negative='oops: 1'
def register(reg):
 reg('hspsngiee','python',['-B','/tools/pulse53b/run.py'],[('v (! 2763)','4'),('code = S: "Hi"\ncode: code + A 33\nv code','Hi!'),('v (@ |1;3*5;27|;1)','15'),(encode('a"b\n'),'a"b\n')],'esolangs.org/w/index.php?title=Here%27s_Some_Predefined_Stuff._Now_Go_Invent_Everything_Else&oldid=187104')
