def isa(s):
 assert "'" not in s and '\\' not in s and s.isprintable()
 return "value\\<open>tl(''X"+s+"'')\\<close>"
wrap={'isasky47':isa}
labels={'isasky47':['Isabelle/HOL','HOL string and list value expressions / CPython WASI']}
negative='value "rev True"'
def register(reg):
 reg('isasky47','python',['-B','/tools/sky58047c/isa.py'],[("value \"rev ''Ada''\"",'adA'),("value \"tl (''cat'' @ ''dog'')\"",'atdog'),("value \"length (rev ''abcdef'')\"",'6'),(isa('abc'),'abc')],'isabelle.in.tum.de/dist/library/HOL/HOL/String.html')
