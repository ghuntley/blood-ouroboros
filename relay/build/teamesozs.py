def pupil(s):
 assert s.endswith('\n')
 assert '\n' not in s[:-1] and '~~' not in s
 return 'out "' + s[:-1] + '"\n' 
wrap={'pupil':pupil}
labels={'pupil':['Pupil','las-r/pupil']}
def register(reg):
 reg('pupil','python',['-B','/tools/teamesozs/main.py','main.pil'],[('out 6 * 7','42\n'),('out "ab" ++ "cd"','abcd\n'),(pupil('hello\n'),'hello\n')],'github.com/las-r/pupil/tree/d5cf7fa5918e4fdccf4a6392244d23d53cdb962f')
