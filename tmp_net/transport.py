# file: transport.py
"""Send numbered messages over TCP and UDP and count what arrives.
Usage: python3 transport.py serve IP   |   python3 transport.py send IP [count]"""
import socket, sys, threading, time
PORT = 7000

def serve(ip):
    u = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); u.bind((ip, PORT))
    t = socket.create_server((ip, PORT))
    def udp():
        got = []
        while True:
            m, who = u.recvfrom(64)
            if m == b"report": u.sendto(f"{len(set(got))} {got == sorted(got)}".encode(), who); got = []
            else: got.append(int(m))
    threading.Thread(target=udp, daemon=True).start()
    while True:
        c, _ = t.accept()
        with c, c.makefile("rw") as f:
            got = [int(x) for x in iter(f.readline, "end\n")]
            f.write(f"{len(got)} {got == sorted(got)}\n"); f.flush()

def send(ip, n):
    b = time.time()
    with socket.create_connection((ip, PORT)) as c, c.makefile("rw") as f:
        for i in range(n): f.write(f"{i}\n"); f.flush()
        f.write("end\n"); f.flush(); got, order = f.readline().split()
    print(f"TCP  sent {n}  arrived {got}  in order {order}  {time.time()-b:.2f} s")
    u = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); u.settimeout(1); b = time.time()
    for i in range(n): u.sendto(str(i).encode(), (ip, PORT))
    spent = time.time() - b
    for _ in range(20):                      # the report can be lost too, so ask again
        u.sendto(b"report", (ip, PORT))
        try: got, order = u.recvfrom(64)[0].decode().split(); break
        except socket.timeout: got = order = "?"
    print(f"UDP  sent {n}  arrived {got}  in order {order}  {spent:.2f} s")

if __name__ == "__main__":
    serve(sys.argv[2]) if sys.argv[1] == "serve" else send(sys.argv[2], int((sys.argv + ["200"])[3]))
