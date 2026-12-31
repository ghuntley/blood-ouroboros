def smplblaze(s):
 assert s.endswith('\n')
 assert not any(c in s[:-1] for c in ['"', '#'])
 return ''.join('speak "'+x+'"\n' for x in s[:-1].split('\n'))
wrap={'smplblaze':smplblaze}
labels={'smplblaze':['Simple Multi-Purpose Logic','BlazePixel76/smpl-lang']}
def register(reg):
 reg('smplblaze','python',['-B','/tools/teamesozd/main.py'],[('speak "hello"','hello\n'),('speak 6 * 7','42\n'),('speak "a"\nspeak "b"','a\nb\n')],'github.com/BlazePixel76/smpl-lang/tree/dc24c167e0852f22ec08e17c11a96700459d695a')
