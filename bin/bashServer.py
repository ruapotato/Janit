#!/usr/bin/python3
import socket,os, platform

os_name = platform.linux_distribution()[0].lower()
if os_name == "":
    os_name = "suse" #work around for https://bugzilla.opensuse.org/show_bug.cgi?id=997614


socket_file="/tmp/" + os_name + "_janit"

print("Using: " + socket_file)

#https://stackoverflow.com/a/9362407/5282272
s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
try:
    os.remove(socket_file)
except OSError:
    pass
s.bind(socket_file)

#fix permissions
os.chmod(_socket_file, 0o666)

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

    #Ex input
    #username:tty2:passwd
    user = data.split(":")[0]
    tty = data.split(":")[1]
    passwd = data.split(":")[-1]

    #check we hare the right user
    #This will not work for /root ... I don't feel like fixing it... (Fix:ln -s /root /home/root)
    pass_path = "/home/" + user + "/.janit/.shit"
    #check if we have a config file for this user
    if os.path.exists(pass_path):
        if not open(pass_path).readlines()[0].strip() == passwd:
            print("bad login attempt")
            continue
    else:
        print("Error reading janit password file")
        continue

    #systemd mount point for pts devices
    if os.path.exists("/dev/mainpts"):
        tty = "/dev/mainpts/" + tty
    else:
        #host os pts devices
        tty = "/dev/pts/" + tty
    print ("User: " + str(user))
    print ("tty: " + str(tty))


    cmd = "setsid su -c 'exec bash <> " + tty + " >&0 2>&1' " + user + " - &"
    print ("CMD: " + cmd)
    os.system(cmd)
    #conn.send(data)
conn.close()
