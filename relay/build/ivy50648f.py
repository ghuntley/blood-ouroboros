import json
D='__INSERT_TABLE__'
def emit(s):
 assert s.endswith('\n') and not any(c in s[:-1] for c in '"\\\n')
 return 'interface IRelay { const String RESULT = "'+s[:3]+'" + "'+s[3:-1]+'"; }\n'
wrap={'aidlivy':emit}
labels={'aidlivy':['AIDL','Android interface constant expression evaluator subset / QuickJS']}
def register(reg):
 reg('aidlivy','qjs',['--std','--script','/tools/ivy50648f.js'],controls,'android.googlesource.com/platform/system/tools/aidl/+/refs/tags/android-15.0.0_r1/aidl_const_expressions.cpp')
controls=[('interface ITest { const int RESULT = 2 + 5 * 8; }\n', '42\n'), ('interface ITest { const String NAME = "good"; const String RESULT = NAME + "bye"; }\n', 'goodbye\n'), ('interface ITest { const int BASE = 11; const int RESULT = (BASE - 1) / 3; }\n', '3\n')]
negative='interface ITest { const String RESULT = 1; }\n'
