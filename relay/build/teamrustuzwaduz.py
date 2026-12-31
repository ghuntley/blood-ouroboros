def waduzitdo(s):
 assert s.endswith('\n') and '\r' not in s
 return ''.join('T:'+t+'\n' for t in s[:-1].split('\n'))+'S:\n'
wrap={'waduzitdo':waduzitdo}
labels={'waduzitdo':['Waduzitdo','Original Rust interpreter of the documented Waduzitdo command set']}
def register(reg):
 reg('waduzitdo','teamrustuzwaduz',[],[
  ('J:2\n*T:missed\n*T:arrived\nS:\nT:ignored\n','arrived\n'),
  ('T:top\nT:\nT:   bottom\nS:\n','top\n\n   bottom\n'),
  ('T:A\nJ:1\nT:B\n*T:C\nS:\n','A\nC\n')
 ],'esolangs.org/wiki/Waduzitdo')
