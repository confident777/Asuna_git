import socket

tcp_sock = socket.socket()
tcp_sock.connect(("socket.cryptohack.org", 13371))
receive_buffer = b""

while True:
    while b"}" not in receive_buffer:
        chunk_data = tcp_sock.recv(1024)
        if chunk_data == b'':
            print(receive_buffer.decode())
            exit()
        receive_buffer += chunk_data

    print(receive_buffer.decode())
    answer = input("")
    tcp_sock.send((answer + '\n').encode())
    receive_buffer = b""
