import json
import re
def source(s):
    return json.dumps(s,ensure_ascii=True)+'\n'
def voclex_source(s):
    terms=[]
    for x in re.split(r'([(){}";,$\\\s])',s):
        if not x:continue
        atom='chr('+str(ord(x))+')' if x.isspace() or x in '(){}";,$\\' else x
        terms.append('output('+atom+');')
    return 'main{'+''.join(terms)+'}\n'
wrap={'tq':source,'voclex':voclex_source}
labels={'tq':['Tq','Tail quote list interpreter / Python WASI']}
reject=('.7','bad index')
def register(reg):
 reg('tq','python',['-B','/tools/comet11b/main.py'],[
  ('1+1," ",2-2','2 0'),
  (".2,6*7","4242"),
  ('"ABC",.1,~.1,f"ABC"','ABCABCCBA1'),
  ('e"20+22"','42'),
  (source('X"Y\n'),'X"Y\n')],'esolangs.org/w/index.php?title=Tq&oldid=96661')
