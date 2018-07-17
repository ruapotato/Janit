#!/usr/bin/python3
import socket,os, platform

osName = platform.linux_distribution()[0].lower()
if osName == "":
  osName = "suse" #work around for https://bugzilla.opensuse.org/show_bug.cgi?id=997614


SocketFile="/tmp/" + osName + "_janit"

print("Using: " + SocketFile)

#https://stackoverflow.com/a/9362407/5282272
s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
try:
    os.remove(SocketFile)
except OSError:
    pass
s.bind(SocketFile)

#fix permissions
os.chmod(SocketFile, 0o666)

s.listen(1)
conn, addr = s.accept()



while True:
    data = conn.recv(1024).decode("utf-8")
    if not data:
      print("New connection")
      conn, addr = s.accept()
      continue
    #read date from connection
    print(data)
    
    user = data.split(":")[0]
    tty = data.split(":")[1]

    tty = "/dev/mainpts/" + tty
    print ("User: " + str(user))
    print ("tty: " + str(tty))
    
    
    cmd = "setsid su -c 'exec bash <> " + tty + " >&0 2>&1' " + user + " - &"
    print ("CMD: " + cmd)
    os.system(cmd)
    #conn.send(data)
conn.close()
