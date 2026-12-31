from json import dumps
def ace(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'print('+dumps(s,ensure_ascii=False)+')\n'
wrap={'ace':ace}
labels={'ace':['ACE','DMClVG/ace']}
def register(reg):
 reg('ace',"teamrusthz",[],[('let say = print\nsay(6 * 7)', '42\n'), ('print("Hi")', 'Hi\n'), ('print("a\\nb")', 'a\nb\n')],'github.com/DMClVG/ace')
