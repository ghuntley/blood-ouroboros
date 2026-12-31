import json,re
def cy(s):
 assert s.isascii() 
 return "printf('%s', '"+json.dumps(s)[1:-1].replace("'",r"\'").replace(')',r'\x29').replace('#',r'\x23').replace(r'\"',r'\x22')+"');\n"
wrap={'cycript':cy}
labels={'cycript':['Cycript','Independent Objective-C string messaging, printf subset and JS bindings / qjs WASI']}
negative='printf("%s", [@"x" bad]);'
controls=[('printf("%s", [@"cat" uppercaseString]);', 'CAT'), ('var x=@"abcd";printf("%i",[x length]);', '4'), ('printf("%s", [@"cat" stringByAppendingString:@"s"]);', 'cats')]
def register(reg):reg('cycript','qjs',['--std', '--script', '/tools/spire48616f/main.js'],controls,'www.cycript.org/manual/')
