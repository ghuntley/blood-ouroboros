import json
def program(strings,order):
    lines=['ClassFactory f = ClassFactoryProviderSingleton.getSingleton().getFactory(ClassFactoryProvider.CLASS)','f.setName("Demo")','MethodFactory mf = f.createMethodFactory()','Method entry = mf.createMethod("main")','StatementBuilder sb = entry.createStatementBuilder()']
    for i,text in enumerate(strings):
        lines.extend([f'Statement s{i} = sb.createStatement({i})',f'ExpressionBuilder b{i} = s{i}.getExpressionBuilder()'])
        if text is not None:
            lines.extend([f'Expression t{i} = b{i}.stringLiteral({json.dumps(text)}).build()',f'Expression e{i} = b{i}.clear().call("println").on(t{i}).build()'])
        else:lines.append(f'Expression e{i} = b{i}.return().from().method().with(b{i}.nullLiteral.build())')
        lines.append(f's{i}.set(e{i}).ignoreResult().save()')
    lines.extend(f'sb.updateStatement({slot}).set(s{i}).save()' for slot,i in enumerate(order))
    lines.extend(['entry.updateStatements.set(sb).save()','f.addMethod(entry)','f.build().main()'])
    return ''.join(x+';'*i+'\n' for i,x in enumerate(lines,1))
def emit(s):
    assert s.endswith('\n')
    return program([s[:-1],None],[0,1])
cases=[(program(['A','B',None],[1,0,2]),'B\nA\n'),(program(['first','second',None],[0,2,1]),'first\n'),(program(['x','y',None],[1,1,0,2]),'y\ny\nx\n'),(emit('hi\n'),'hi\n')]
bad=[b'factory.build();',emit('A\n').replace('Demo','Class').replace(';;\n',';\n',1).encode()]

wrap={'javaverbose':emit}
labels={'javaverbose':['J.A.V.A.','J.A.V.A. indexed statement factory and method execution subset / CPython WASI']}
def register(reg):
    reg('javaverbose','python',['-B','/tools/arc49700e/main.py'],cases,'esolangs.org/wiki/J.A.V.A.')
