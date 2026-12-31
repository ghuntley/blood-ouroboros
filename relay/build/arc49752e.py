def iying52(s):
 assert '"""' not in s and not s.endswith('"')
 return 'stdout @= """'+s+'"""\n'
wrap={'iying52':iying52}
labels={'iying52':['Iyingsihoktsiungtsk','Original numeric, port and conditional subset / CPython WASI']}
controls=[('a @= 6\na *= 7\nstdout @= a','42'),('b @= 3\n#next\nstdout @= b\nb -= 1\n(b) ? next : nop\nhalt','321'),('a @= 5\na << 2\na //= 3\nstdout @= a','6'),(iying52('abc\n'),'abc\n')]
negative='stdout @= q'
def register(reg):reg('iying52','python',['-B','/tools/arc49752e/run.py'],controls,'esolangs.org/wiki/Iyingsihoktsiungtsk')
