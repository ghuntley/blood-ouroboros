import json
def qml(s):
 return 'import QtQml\nQtObject { '+s+' }\n'
def encode(s):
 assert s.endswith('\n')
 return qml('property string payload: '+json.dumps(s[:-1],ensure_ascii=False)+'; Component.onCompleted: console.log(payload)')
wrap={'qtqml':encode}
labels={'qtqml':['QML','Local QtQml property binding subset / QuickJS WASI']}
controls=[
 (qml('property int a: 5; readonly property int b: a * 7; Component.onCompleted: { console.log(b); a = 6; console.log(b); }'),'35\n42\n'),
 (qml('id: root; property int b: root.a * 2; property int a: 3; Component.onCompleted: { b = 17; a = 20; console.log(b); }'),'17\n'),
 (qml('property int n: 2; property string s: n > 1 ? "many" : "one"; Component.onCompleted: console.log(s)'),'many\n'),
 (encode('A"b\\c\nX\n'),'A"b\\c\nX\n')]
def register(reg):
 reg('qtqml','qjs',['--std','--script','/tools/atlas27d.js'],controls,'doc.qt.io/qt-6/qtqml-syntax-propertybinding.html')
