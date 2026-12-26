# file: lb-lab.sh
# Three web servers behind one address, with health checks. Usage: bash lb-lab.sh up|down
source ./lab.sh
clean; [ "${1:-up}" = down ] && exit 0
switch sw; for h in lb user web1 web2 web3; do node $h; wire $h eth0 sw $h; port sw $h; done
addr lb eth0 10.20.8.2/24; addr user eth0 10.20.8.50/24
for i in 1 2 3; do addr web$i eth0 10.20.8.1$i/24
  run web$i python3 -c "
import http.server as h
class H(h.BaseHTTPRequestHandler):
    def do_GET(s): s.send_response(200); s.send_header('Content-Length','5'); s.end_headers(); s.wfile.write(b'web$i\n')
    def log_message(s,*a): pass
h.ThreadingHTTPServer(('',80),H).serve_forever()" >/dev/null 2>&1 & done
cat > /tmp/kfl-haproxy.cfg <<'C'
global
  maxconn 2000
defaults
  mode http
  timeout connect 1s
  timeout client 5s
  timeout server 5s
  option redispatch
  retries 2
frontend www
  bind 10.20.8.2:80
  default_backend pool
backend pool
  balance roundrobin
  option httpchk GET /healthz
  default-server check inter 500ms fall 2 rise 2
  server web1 10.20.8.11:80
  server web2 10.20.8.12:80
  server web3 10.20.8.13:80
C
run lb haproxy -c -f /tmp/kfl-haproxy.cfg >/dev/null 2>&1; run lb haproxy -D -f /tmp/kfl-haproxy.cfg >/dev/null 2>&1; sleep 2
hits() { for i in $(seq "$1"); do run user curl -s -m 3 http://10.20.8.2/ || echo error; done | sort | uniq -c | tr -s ' ' | tr '\n' ';'; echo; }
say "30 requests, all servers healthy"; hits 30
say "web2 dies: requests during and after"; ip netns pids ${P}web2 | xargs kill; hits 30; sleep 2; hits 30
