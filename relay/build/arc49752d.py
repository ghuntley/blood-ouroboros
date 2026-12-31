def mess52(s):
 assert ',' not in s and '+' not in s and '-' not in s
 return 'msg='+s+',$msg,\n'
wrap={'mess52':mess52}
labels={'mess52':['What a mess!','Original integer and string variable subset / CPython WASI']}
controls=[('a=7,b=2,c=a-b,$c,','5'),('name=cat,x=name+fish,$x,','catfish'),('x=4,x>3?$x:$bad,','4'),('x=0,x<3:x=x+1,$x,','3')]
negative='$bad,'
def register(reg):reg('mess52','python',['-B','/tools/arc49752d/run.py'],controls,'esolangs.org/wiki/What_a_mess!')
