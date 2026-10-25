from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
import json,time,os
ROOT=Path(__file__).resolve().parents[1]/'审核'
os.chdir(ROOT)
class Handler(SimpleHTTPRequestHandler):
 def do_POST(self):
  if self.path!='/playback-log':self.send_error(404);return
  data=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
  with (ROOT/'浏览器连续回放证据.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps({'received_time':time.time(),**data},ensure_ascii=False)+'\n')
  self.send_response(200);self.end_headers();self.wfile.write(b'ok')
 def log_message(self,*args):pass
ThreadingHTTPServer(('127.0.0.1',8768),Handler).serve_forever()
