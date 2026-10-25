import socket,json,sys,pathlib
if sys.argv[1]=='file':
    request={'type':'execute_code','params':{'code':pathlib.Path(sys.argv[2]).read_text(encoding='utf-8')}}
else:
    request=json.loads(sys.argv[1])
with socket.create_connection(('127.0.0.1',9876),10) as connection:
    connection.settimeout(55)
    connection.sendall(json.dumps(request).encode())
    response=b''
    while True:
        chunk=connection.recv(65536)
        if not chunk: raise RuntimeError('Connection closed before JSON response')
        response+=chunk
        try: result=json.loads(response); break
        except json.JSONDecodeError: pass
print(json.dumps(result,ensure_ascii=True))
if result.get('status')!='success': sys.exit(1)
