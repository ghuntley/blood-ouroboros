def main(body):
 return 'active class Main\n  def main() : unit\n    '+body.replace('\n','\n    ')+'\n  end\nend\n'
def encode(s):
 assert s.endswith('\n')
 text=s[:-1].translate({34:'\\"',92:'\\\\',10:'\\n',9:'\\t',13:'\\r'})
 return main('let\n  message = "'+text+'"\nin\n  println(message)\nend')
wrap={'encore':encode}
labels={'encore':['Encore','Encore sequential Main subset / Python WASI']}
controls=[
 (main('var i = 3\nwhile i > 0 do\n  println(i)\n  i = i - 1\nend'),'3\n2\n1\n'),
 (main('var sum = 0\nfor n <- [1..5] by 2 do\n  sum = sum + n\nend\nprintln(sum)'),'9\n'),
 (main('let\n  a = 6\n  b = 7\nin\n  if b > a then\n    println(a*b)\n  else\n    println(0)\n  end\nend'),'42\n'),
 (encode('a"b\\c\nd\t%{}\n'),'a"b\\c\nd\t%{}\n')]
def register(reg):
 reg('encore','python',['-B','/tools/orbit12a/encore.py'],controls,'github.com/parapluu/encore/tree/5ea0e549ceed2ef1030d7f192032b8b342ef0f59')
