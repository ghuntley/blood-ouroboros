# SPDX-License-Identifier: 0BSD
import base64,spr52055e as post
D=post.D
def lit(s):return '('+base64.b64encode(s.encode()).decode()+')‗'
def dynamic(s):return s.translate({ord(c):lit(post.dynamic(c)) for c in '0123456789abcdefX'})
def emit(s):
 p=post.Source(D.join(map(lit,s.split(D))))
 p.raw=s
 return p
wrap={'bi2d55':emit}
labels={'bi2d55':['(...) IS 2D!!','BI2D straight-line Base64 stack expressions, arithmetic, string operations and output / CPython WASI']}
negative='(QQ==)‗‗'
def register(reg):reg('bi2d55','python',['-B','/tools/spr52055g/main.py'],[('(SGk=)⊗‗‗','HiHi'),('Ag==Aw==+‖','5'),('(YWJj)!‗','bc'),('(YWJj):‗','ab')],'esolangs.org/wiki/(...)_IS_2D!!')
