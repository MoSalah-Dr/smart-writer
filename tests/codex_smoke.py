"""Offline Codex CLI integration test. An in-process loopback fixture supplies all model events."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import tomllib

repo = Path(__file__).resolve().parents[1]
plugin = repo/'plugins/smart-writer'
roles = {f.stem: tomllib.loads(f.read_text(encoding='utf-8')) for f in (plugin/'agents').glob('*.toml')}


class Fixture(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        data = self.rfile.read(int(self.headers['Content-Length']))
        request = json.loads(data)
        role = self.server.role
        body = json.dumps(request['input'], ensure_ascii=False)
        signature = json.dumps(roles[role]['developer_instructions'].strip()[:1500], ensure_ascii=False)[1:-1]
        child = signature in body
        item = dict(type='message', role='assistant', id='msg_fixture',
                    content=[dict(type='output_text',text='fixture done')])
        if child:
            self.server.selection = (request.get("model"), (request.get("reasoning") or {}).get("effort"))
            tools = request.get("tools", []) + [t for i in request["input"] if i.get("type") == "additional_tools" for t in i["tools"]]
            self.server.has_shell = (any(t.get('name') == 'exec_command' for t in tools)
                                     or 'declare const tools: { exec_command(' in json.dumps(tools))
            self.server.called = True
        elif not self.server.sent:
            self.server.sent = True
            self.server.skills = [s for s in ['new-paper','abbreviations','academic-writing','citations','humanizer']
                                  if ("smart-writer:"+s+":").encode() in data]
            item = dict(type='function_call', name='spawn_agent', namespace='multi_agent_v1',
                        call_id='call_fixture', id='fc_1',
                        arguments=json.dumps(dict(agent_type=role,message='Role loading test only.')))
        else:
            for _ in range(50):
                if self.server.called:
                    break
                time.sleep(.05)
        self.send_response(200)
        self.send_header('Content-Type','text/event-stream')
        self.end_headers()
        events = [dict(type='response.created', response=dict(id='resp_fixture')),
                  dict(type='response.output_item.done', output_index=0, item=item),
                  dict(type='response.completed',response=dict(id='resp_fixture',status='completed',output=[item]))]
        for ev in events:
            self.wfile.write(('data: '+json.dumps(ev)+'\n\n').encode())


def main():
    with tempfile.TemporaryDirectory(dir=repo.parent) as tmp, ThreadingHTTPServer(('127.0.0.1',0),Fixture) as server:
        home=Path(tmp)/'cli'
        home.mkdir()
        env=dict(os.environ,CODEX_HOME=str(home),SMART_WRITER_BASE_DIR=str(Path(tmp)/'samples'))
        env.pop('OPENAI_API_KEY',None)
        env.pop('CODEX_API_KEY',None)
        def run(*args):
            return subprocess.run(args,cwd=tmp,env=env,timeout=40,capture_output=True,text=True,check=True)
        run(sys.executable, str(repo/'install.py'))
        assert len(roles)==5
        threading.Thread(target=server.serve_forever,daemon=True).start()
        try:
            for name in sorted(roles):
                server.role=name
                server.sent=server.called=False
                server.skills=[]
                result=run('codex','exec','--ephemeral','--skip-git-repo-check','--sandbox','read-only',
                           '-c','model_provider="fixture"','-c','model_providers.fixture={name="Fixture",'
                           f'base_url="http://127.0.0.1:{server.server_port}/v1",'
                           'wire_api="responses",request_max_retries=0,stream_max_retries=0}',
                           '-m','gpt-5.5','Local integration test')
                assert len(server.skills)==5,server.skills
                assert server.called, result.stderr[-1200:]
                assert server.has_shell == (name == 'sw_citation_finder'), name
                expected = (roles[name]['model'], roles[name]['model_reasoning_effort'])
                assert server.selection == expected, (name, server.selection, expected)
                print(name, *server.selection, 'OK', flush=True)
        finally:
            server.shutdown()
        run(sys.executable,str(repo/'install.py'),'--remove')
        assert not list((home/'agents').glob('sw_*.toml'))


if __name__=='__main__':
    main()
