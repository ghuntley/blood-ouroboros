import json
def emit(expression):
 return '''api v0.1

open behavior relay uses [Std.Out] fails {Io.Denied} =
  seq:
    region r0:
      track Std.Out.emit['''+expression+'''] ::
        Ok _ -> done
        Err e -> fail e
'''
def thorn(s):
 assert s.endswith('\n') and len(s.splitlines())==1
 return emit(json.dumps(s[:-1],ensure_ascii=False))
labels={'thorn':['THORN','lam2012/Thorn']}
wrap={'thorn':thorn}
def register(reg):
 reg('thorn','python',['-B','/tools/pyqt2170b/thorn.py'],[(emit('6 * 7'),'42\n'),(emit('8 + 9'),'17\n'),(thorn('a"b\\c\n'),'a"b\\c\n')],'github.com/lam2012/Thorn')
