#this will run and yield the output of bash and will display its output in the top blue box

def get_slaves():
    raw = get_slaves_raw()
    return_data = []
    for less_raw in raw.strip('/').split('/'):
        return_data.append("/dev/pts/" + str(less_raw))
    return return_data

def get_slaves_raw():
    os.lseek(slave_fd, 0, os.SEEK_SET)
    buf = mmap.mmap(slave_fd, mmap.PAGESIZE, mmap.MAP_SHARED, mmap.PROT_READ)
    msg = str(buf.readline())
    #debug(msg[:200], Level=2)
    msg = ':'.join(msg.split(':')[:-1]).split("'")[-1]
    return(msg)

def add_slave(pid):
    global slaves
    offset = get_slaves_raw()
    offset = len(offset)
    #debug("Useing offset of: " + str(offset), Level=2)
    os.lseek(slave_fd, offset, os.SEEK_SET)
    buf = mmap.mmap(slave_fd, mmap.PAGESIZE, mmap.MAP_SHARED, mmap.PROT_WRITE)
    TTY = subprocess.check_output(['ps', 'hotty', str(pid)]).strip().decode()
    TTY = TTY.split("pts")[-1] + ":" # cut off pts and add a : for spacing
    #slaves.append(TTY)
    for index in range(offset, offset + len(TTY)):
        buf[index] = ord(TTY[index - offset])
    #buf.write(TTY.encode())
    #debug("Slaves: " + get_slaves_raw(), Level=2)


def bash_attach(native_bash=True):
    global output_data
    global out_put_screen
    global bash_process_list
    global masters
    global slaves
    #run bash while piping it's ouput/err/in to new pts

    #init process list if needed
    if 'bash_process_list' not in list(globals().keys()):
        bash_process_list = []
    #attach to current screen
    my_screen = out_put_screen


    if native_bash:
        bash_cmd = "bash"
    else: #deprecated
        bash_cmd = "bash"

    #Thanks! https://stackoverflow.com/a/52157066/5282272
    # fork this script such that a child process writes to a pty that is
    # controlled or "spied on" by the parent process

    (child_pid, new_master_handle) = pty.fork()
    masters.append(new_master_handle)
    # A new child process has been spawned and is continuing from here.
    # The original parent process is also continuing from here.
    # They have "forked".

    if child_pid == 0:
        debug("This is the child process fork, pid %s" % os.getpid())
        #debug("Child process will run a subprocess controlled by the parent process", Level=2)
        #debug("All output, including this text, will be written to a pty and handled ", Level=2)
        #debug("by the parent process.", Level=2)
        add_slave(os.getpid())
        #TTY = "/dev/" + subprocess.check_output(['ps', 'hotty', str(os.getpid())]).strip().decode()
        #debug("TTY: " + TTY, Level=2)
        #debug(str(os.ttyname(masters[-1])), Level=2)
        # redirect stdout/stderr if you want to here
        #slaves.append(TTY)

        bash_process_list.append(subprocess.run(bash_cmd))


    else:
        debug("This is the parent process fork, pid %s" % os.getpid())
        #debug("the fd being read from, %s, is not stdout nor stderr; it is " % bash_process_list[-1], Level=2)
        #debug("simply what the child is trying to write to its tty. ", Level=2)
        #debug("stdout/stderr are combined along with terminal escape codes.", Level=2)
        debug(get_slaves())
        #print()
        # Read initial output of child process before "typing" anything in its pty
        #sys.stdout.write(os.read(masters[-1], 1024).decode())
        #print()

        # Run any bash commands you want. I/O to the fd is handled as if you are typing
        # at a terminal.
        #os.write(fd, "ls\n".encode())
        #os.write(fd, "which git\n".encode())
        # you can even test tab completions
        #os.write(fd, "git sta\t\t".encode())

        while True:
            try:
                data = os.read(masters[my_screen], 1026)
            except Exception:
                #time.sleep(.2)
                continue
            yield data


#will Attach to current screen
def bash_screen_ref(**kwargs):
    global streams
    global screens
    global output_data
    global out_put_screen
    global input_focus
    global TTYReady
    global history_buffer
    global bash_buff_size

    #store current output screen
    debug("OPENING SCREEN WITH DISPLAY: " + str(out_put_screen))
    this_output_screen = out_put_screen
    output_index = 0
    for output_bit in bash_attach(**kwargs):

        if not RUNNING:
            debug("end bash")
            exit()
        #debug("output_bit: " + str(output_bit))

        #feed vt100 into pyte
        if this_output_screen != out_put_screen:
            streams[this_output_screen].feed(output_bit)
        else:
            VT = output_bit.decode('utf-8')
            #update main terminal
            vt_write(VT)
            #update virt terminal
            streams[this_output_screen].feed(output_bit)
            #TODO write to slaves too, for clean history loading/switching.
        #read screen data
        tmp_data = screens[this_output_screen].buffer
        debug(screens[this_output_screen].lines, Level=2)
        #debug(tmp_data, Level=2)
        #debug(str(screens[this_output_screen]._history_screen(5,5,history=100,ration=0.5)), Level=2)
        #for l in range(0, 24):
            #for r in range(0,80):
                #debug(str(l) + " " + str(r) + str(screens[this_output_screen].buffer[l][r]), Level=2)

        if tmp_data != "":
            output_data[this_output_screen] = tmp_data

            #if out_put_screen == this_output_screen and TTYReady:
                #debug("printing data to stdout")
                #update_display(std="out")


def bash_run(cmd, ctl_term=False):
    cmd = cmd + "\n"
    if not ctl_term:
        try: #If tty are opened fast, this can crash
            os.write(masters[out_put_screen], cmd.encode())
        except Exception:
            time.sleep(.2) #wait for tty
            bash_run(cmd)
    else:
        os.write(masters[0], cmd.encode())
    #for byte in cmd + "\n":
        #os.write(master, bytes(byte, 'utf-8'))
