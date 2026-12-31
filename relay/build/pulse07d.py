def turth(s):
    assert s.endswith('\n')
    return ''.join('Output "'+line+'"\n' for line in s[:-1].split('\n'))
wrap={'turth':turth}
labels={'turth':['Turth-machine','A / independent indentation interpreter']}
negative={'turth':'If the 1 is 1\nOutput 0'}
def register(reg):
    reg('turth','python',['-B','/tools/pulse07d/main.py'],[
      ('Output "Hello World"','Hello World\n'),
      ('If the 1 is 2\n Output 0\nWhereas if 2 is 2\n Repeat 2\n  Output 42','42\n42\n'),
      ('Ask for input\nIf the input is \n Output "empty"\nWhereas if 1 is 1\n Output "bad"','empty\n'),
      (turth('A "quoted" line\nB\n'),'A "quoted" line\nB\n')
    ],'esolangs.org/w/index.php?title=Turth-machine&oldid=78379')
