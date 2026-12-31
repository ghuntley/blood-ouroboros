def yachayl(s):
 assert '"' not in s
 return '"'+s+'"\n'
wrap={'yachayl':yachayl}
labels={'yachayl':['YachayL','Zethearc/YachayL']}
def register(reg):
 reg('yachayl','python',['-B','/tools/pyad9/run.py'],[('6*7','42'),('"foo" + "bar"','foobar'),(yachayl('ab\ncd\n'),'ab\ncd\n')],'github.com/Zethearc/YachayL')
