def smpl(s):
 assert '"' not in s
 return 'mod relay; fn main() -> String {return "'+s+'";}\n'
wrap={'smpl':smpl}
labels={'smpl':['SMPL','smpli']}
def register(reg):
 reg('smpl','teamrustcx',[],[('mod relay; fn main() -> int {return 6*7;}','42'),('mod relay; fn main() -> String {return "Hi";}','Hi')],'github.com/InnPatron/smpl')
