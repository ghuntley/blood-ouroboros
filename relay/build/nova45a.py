import json
def agent(body,extra=''):
    return '''import io.sarl.api.core.Logging
import io.sarl.api.core.Lifecycle
import io.sarl.api.core.Initialize
import io.sarl.api.core.Destroy
agent Relay {
uses Logging, Lifecycle
'''+extra+'on Initialize {\n'+body+'\nkillMe()\n}\n}\n'
def sarl(s):
    assert s.endswith('\n')
    t=json.dumps(s[:-1],ensure_ascii=False)
    return agent('val source = '+t+'\nprintln(source)')
def commandlet(body):
    return 'class RelayCommandlet extends Commandlet;\nfunction int Main(string Parms) {\n'+body+'\nreturn 0;\n}\n'
def unreal(s):
    assert s.endswith('\n')
    text=' $ Chr(10) $ '.join(json.dumps(line,ensure_ascii=False) for line in s[:-1].split('\n'))
    return commandlet('local string text;\ntext = '+text+';\nLog(text);')
wrap={'sarl':sarl,'unrealscript':unreal}
labels={'sarl':['SARL','Local SARL agent lifecycle subset / CPython WASI'],'unrealscript':['UnrealScript','Local UnrealScript commandlet subset / CPython WASI']}
def register(reg):
    reg('sarl','python',['-B','/tools/nova45a/sarl.py'],[
        (agent('doubleIt()\nprintln(count)','var count = 21\ndef doubleIt {\ncount = count * 2\n}\n'),'42\n'),
        (agent('println("start")','on Destroy {\nprintln("stop")\n}\n'),'start\nstop\n'),
        (agent('val x = 6 * 7\nprintln("answer " + x)'),'answer 42\n')],'www.sarl.io/docs/official/getstarted/AgentIntroduction.html')
    reg('unrealscript','python',['-B','/tools/nova45a/unreal.py'],[
        (commandlet('local int x; x = 6 * 7; Log("value" @ X);'),'value 42\n'),
        (commandlet('Log(Caps(Left("hello",2)) $ Chr(33));'),'HE!\n'),
        (commandlet('Log(Right("abc",2) @ Len("team"));'),'bc 4\n')],'wiki.beyondunreal.com/index.php/HelloWorldCommandlet')
