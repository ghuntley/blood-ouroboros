import re
def key(s):
 return '+'.join('"'+c+'"[1]' for c in s)
def number(n):
 return '+'.join('*'.join([x]+['(5+5)']*i) for i,x in enumerate(str(n)[::-1]) if x!='0') or '0'
def spaced(s):
 assert s.endswith('\n') and s.isascii()
 # In Spaced, "" becomes a one-space string. []+[] yields the empty string.
 prologue='s='+key('split')+';j='+key('join')+';c=([]+[])['+key('constructor')+']['+key('fromCharCode')+'];'
 parts=[]
 for chunk in re.findall(r'[!-!#-\[\]-~]+|.',s[:-1],re.S):
  if chunk==' ':parts.append('""')
  elif chunk in ['"',chr(92)] or ord(chunk[0])<32:parts.append('c('+number(ord(chunk))+')')
  else:parts.append('"'+chunk+'"[s]("")[j]([]+[])')
 return prologue+('+'.join(parts) or '[]+[]')+'\n'
wrap={'spaced':spaced}
labels={'spaced':['Spaced','Original Spaced evaluator / QuickJS']}
def register(reg):
 reg('spaced','qjs',['--std','--script','/tools/worldlane06-spaced.js'],[
 ('x=8;x*5+2','42\n'),('"abc"[3]','b\n'),('x="ab";x[3]+x[1]','ba\n')],'github.com/ConorOBrien-Foxx/spaced')
