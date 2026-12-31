import json
def program(body):
    return 'using System;\nagent Program : channel Microsoft.Axum.Application {\npublic Program() {\nString[] args = receive(PrimaryChannel::CommandLine);\n'+body+'\nPrimaryChannel::ExitCode <-- 0;\n}\n}\n'
def encode(s):
    return program('Console.Write('+json.dumps(s)+');')
wrap={'axum37':encode}
labels={'axum37':['Axum','Axum single Application channel agent / Python WASI']}
controls=[
(program('Console.WriteLine(args.Length);'),'0\n'),
(program('int x = 6; Console.Write(x * 7);'),'42'),
(program('String label = "hello"; Console.WriteLine(label.ToUpper());'),'HELLO\n'),
(encode('Hi\\\n"'),'Hi\\\n"')]
negative=program('String[] more = receive(PrimaryChannel::CommandLine);')
def register(reg):
    reg('axum37','python',['-B','/tools/pulse37d/run.py'],controls,'research.tedneward.com/languages/dotnet/axum/ProgrammersGuide.pdf')
