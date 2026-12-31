def mystery(s):
    assert s.endswith('\n')
    return '→『'+s[:-1].replace('\\','\\x5c').replace('"','\\x22').replace('』','\\』').replace('\n','\\n')+'』\n'
wrap={'mystery':mystery}
labels={'mystery':['Mystery','PSTF / independent scalar interpreter']}
negative={'mystery':'#x①;ò($x$<3){$x$++'}
def register(reg):
    reg('mystery','python',['-B','/tools/pulse07a/main.py'],[
      ('→『Hello, world!』','Hello, world!\n'),
      ('#x←1;ò($x$≤3){→$x$;$x$++}','1\n2\n3\n'),
      ('#x①;$x$←6×7;($x$м2=0)?{→『even 』,$x$}:{→『odd』}','even 42\n'),
      (mystery('A"b\\c』\n'),'A"b\\c』\n')
    ],'esolangs.org/w/index.php?title=Mystery&oldid=185575')
