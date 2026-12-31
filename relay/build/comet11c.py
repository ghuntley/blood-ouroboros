def source(s):
    assert ';' not in s
    return '...:program:'+s+';..:program;.;\n'
wrap={'dots':source}
labels={'dots':['Dots','Variable and literal interpreter / Python WASI']}
reject=('..:abc;','missing halt')
def register(reg):
 reg('dots','python',['-B','/tools/comet11c/main.py'],[
  ('...:greeting:Hello;..:greeting;..:, world!;.;','Hello, world!'),
  ('...:a:42;...:b:7;..:b;..:a;..:b;.;','7427'),
  ('...:a:b;...:b:c;..:a;.;','b'),
  (source('alpha:beta\n'),'alpha:beta\n')],'esolangs.org/w/index.php?title=Dots&oldid=125101')
