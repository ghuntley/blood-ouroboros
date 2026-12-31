def encode(s):
    assert '』' not in s
    if s.endswith('\n'):
        return '出『'+s[:-1]+'』\n'
    return '说『'+s+'』\n'
wrap={'chanpstf':encode}
labels={'chanpstf':['禅','PSTF expression and output interpreter / CPython WASI']}
def register(reg):
    reg('chanpstf','python',['-B','/tools/atlas20b/chan.py'],[
      ('赋甲四〇赋乙贰出甲加乙','42\n'),
      ('赋丙八四若丙除二等四二做出龤否出〇止','问天地好在\n'),
      ('赋甲写六说甲加一','67'),
      ('出『a\nb』说“c”','a\nb\nc'),
      (encode('test "hello"\n'),'test "hello"\n')
    ],'esolangs.org/w/index.php?title=%E7%A6%85&oldid=185320')
