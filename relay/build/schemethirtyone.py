def gs2(s):
 assert s.isascii() and not set(s).intersection('\0\x05\x06\x07')
 return '\x04'+s+'\x05'
wrap={'gs2':gs2}
labels={'gs2':['gs2','Scheme bytecode interpreter']}
def register(reg):
 reg('gs2','qjs',['--std','--script','/tools/schemethirtyone/gs2.js'],[
 ('\x16\x172','42'),
 ('\x04abcd\x05@ .','abcd4'),
 ('\x04Hi\x07!\x06','Hi!'),
 ('\x15\x08@2\x09 ','25'),
 ('\x04abc\x05 ','cba'),
 (gs2('hi"there\n'),'hi"there\n')],
 'github.com/nooodl/gs2')
