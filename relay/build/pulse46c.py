def pyl(s):
 assert '"' not in s
 return '"'+s+'")'
wrap={'pylongolf':pyl}
labels={'pylongolf':['Pylongolf','Original stack and arithmetic subset / CPython WASI']}
controls=[('6 7*)','42'),('12 34~','1234'),('9."12"[ 3+)','15'),('1 2\')','2'),(pyl('Ab\nc'),'Ab\nc')]
negative='2+'
def register(reg):
 reg('pylongolf','python',['-B','/tools/pulse46c.py'],controls,'esolangs.org/w/index.php?title=Pylongolf&oldid=197803')
