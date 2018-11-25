#!/usr/bin/python3

import socket
#https://stackoverflow.com/a/9362407/5282272

s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
s.connect("/tmp/suse_janit")
s.send(b'david:14:lkte9st8rxqmbg71il5sh530ryrb2n')
data = s.recv(1024)
#s.close()
print('Received ' + repr(data))
