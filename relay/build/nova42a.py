import json
def sj(s):
    assert s.endswith('\n') and s.isascii()
    return '`'+json.dumps(s[:-1])[1:-1].replace('`','\\`').replace('${','\\${')+'`(log.console);\n'
def shader(body):
    return '#version 450\n#extension GL_EXT_debug_printf : require\nlayout(local_size_x=1) in;\nvoid main() {\n'+body+'\n}\n'
def glsl(s):
    assert s.isascii()
    return shader('debugPrintfEXT('+json.dumps(s.replace('%','%%'))+');')
wrap={'scriptjava':sj,'glsl':glsl}
labels={'scriptjava':['ScriptJava','ScriptJava reversed expressions, block and log subset / CPython WASI'],'glsl':['OpenGL Shading Language','Single invocation GLSL compute and EXT_debug_printf subset / CPython WASI']}
controls={
'scriptjava':[('("B" + "A")(log.console);','AB\n'),
('let n = 5;\n(1 - n)(log.console);','4\n'),
('{\nfalse(log.console);\n"ih"(log.console);\n}','hi\ntrue\n'),
(sj('`"\\\n\t${x}\n'),'`"\\\n\t${x}\n')],
'glsl':[(shader('vec3 p = vec3(3.0,4.0,0.0);\ndebugPrintfEXT("%d",int(length(p)));'),'5'),
(shader('vec2 a = vec2(2.0,3.0);\ndebugPrintfEXT("%d",int(dot(a,a.yx)));'),'12'),
(shader('int x = clamp(42,1,7);\ndebugPrintfEXT("%d:%d",x,x+1);'),'7:8'),
(glsl('a %d\n"b"\\'),'a %d\n"b"\\')]}
negative={'scriptjava':'console.log("not swapped");','glsl':shader('debugPrintfEXT("%d",int(vec2(1.0,2.0).z));')}
refs={'scriptjava':'github.com/epic-pigeon/scriptjava/blob/3cce4ec5a749b998631ce4238cda9389be82cad1/scriptjava.js','glsl':'vulkan.lunarg.com/doc/view/1.4.363.0/windows/antora/glslext/latest/glslext/ext/GLSL_EXT_debug_printf.html'}
def register(reg):
    for n in wrap:reg(n,'python',['-B','/tools/nova42a.py',n],controls[n],refs[n])
