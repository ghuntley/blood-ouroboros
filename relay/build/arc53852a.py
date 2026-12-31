def cw52(s):
 assert s.endswith('\n')
 return ''.join('ty '+x+'\n' for x in s[:-1].split('\n'))
wrap={'cw52':cw52}
labels={'cw52':['Coursewriter III','CAI typeout, counters and conditional branches / CPython WASI']}
controls=[('ad 9//c1\nad -2//c1\nfn dc//c1','7\n'),('br last\nty omit\nlast ty answer','answer\n'),('ad -1//c1\nagain ty A\nad 1//c1\nbr again//c1//0','A\nA\n'),(cw52('hello\nworld\n'),'hello\nworld\n')]
negative='br missing'
def register(reg):reg('cw52','python',['-B','/tools/arc53852a/run.py'],controls,'files.eric.ed.gov/fulltext/ED089785.pdf')
