import socket
server=socket.socket(socket.AF_INET,socket.SOCK_STREAM)#ipv4,tcp
server.bind(("127.0.0.1",8000))#claiming this ip and port
server.listen()
print("listening on hhtp://127.0.0.1:8000")

while True:
    connection,address=server.accept() # wait for a client
    with connection:
        request=connection.recv(4096)# read the request bytes
        print(request.decode())
        
        body="<h1>Hello from my server</h1>".encode()
        head=(
             "HTTP/1.1 200 OK\r\n"
            "Content-Type: text/html\r\n"
            f"Content-Length: {len(body)}\r\n"
            "Connection: close\r\n"
            "\r\n"  # the blank line
        )
        connection.sendall(head.encode()+body)
        