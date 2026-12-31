D='__INSERT_TABLE__'
def lines(s):
 return ''.join('output("'+s[i:i+1024]+'")\n' for i in range(0,len(s),1024))
def expand(d):
 return lines(d.encode('ascii').hex().upper())
class Flip(str):
 def __new__(cls,s):
  item=str.__new__(cls,'start(0)\n'+D.join(map(lines,s.split(D)))+'stop')
  item.target=s.target
  return item
def squirrel(item):
 def quote(s):return '@"'+s.replace('"','""')+'"'
 left,right=item.target.split(D)
 return '''function hex(s,out){local h="0123456789ABCDEF";foreach(c in s){local i=c/16; local j=c%16;out+=h.slice(i,i+1)+h.slice(j,j+1);if(out.len()>=1024){print("output(\\""+out+"\\")\\n");out="";}}if(out.len()>0)print("output(\\""+out+"\\")\\n");}print("start(0)\\n");hex('''+quote(left)+',"!");hex('+quote(D)+',"");hex('+quote(right)+',"");print("stop");'
wrap=dict(squirrel=squirrel,flipscript=Flip)
labels={'flipscript':['Flipscript','bangyen/esolangs']}
def register(reg):
 reg('flipscript','python',['-B','/tools/esohost/main.py','flipscript'],[('start(0)\noutput("A")','A'),('start(0)\nnum A = 6*7\noutput(A,new)\nstop','42\n')],'github.com/bangyen/esolangs/tree/3ad535f26f053627e2a35ab407e70f39640729d4/src/esolangs/languages/flipscript')
