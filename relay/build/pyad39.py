import json
def bluestar(s):
 assert s.endswith('\n')
 value=s[:-1]
 suffix=''
 for k in (92,39,34,10,9,13):
  token='~BS'+str(k)+'~'
  assert token not in s
  if chr(k) in value:
   value=value.replace(chr(k),token)
   suffix+=".replace('"+token+"',chr("+str(k)+"))"
 return "update var:msg (in='"+value+"'"+suffix+")\nsay=msg\n"
def cejbsbdsl(s):
 assert s.endswith('\n') and s[0] not in '!?#$'
 return json.dumps({'init':['!jump emit'],'emit':[s[:-1],'!end']},separators=(',',':'))+'\n'
wrap={'bluestar':bluestar,'cejbsbdsl':cejbsbdsl}
labels={'bluestar':['BlueStar','dexxstar1854/bluestar'],'cejbsbdsl':['CEJBSBDSL','TheSpaceTrail/CEJBSBDSL']}
def register(reg):
 reg('bluestar','python',['-B','/tools/pyad39/run.py'],[('data num x(7)\nsay=x*6','42\n'),('data bol b(yes)\nif b = yes /\n    say=5','5\n'),(bluestar('a"b\'c\\d\nx\n'),'a"b\'c\\d\nx\n')],'github.com/dexxstar1854/bluestar')
 reg('cejbsbdsl','python',['-B','/tools/pyad39/cejbsbdsl.py'],[('{"init":["!store x 7","$x"]}','7\n'),('{"init":["!jump target","skip"],"target":["yes","!end","no"]}','yes\n'),(cejbsbdsl('a"b\'c\\d\nx\n'),'a"b\'c\\d\nx\n')],'github.com/TheSpaceTrail/CEJBSBDSL')
