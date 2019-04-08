def watch(args):
  if args[0] == "sync":
    myScreen = janit.outPutScreen #only print to one tty
    yield 'sync;echo "Done"'
    janit.print("\n\n\n\n\nDirty Data: " + str(_dirtyData()) + " kB", screen=myScreen)
    while _dirtyData() > 10000: #kB
      janit.print('\033[2J')
      janit.print("\n\n\n\n\nDirty Data: " + str(_dirtyData()) + " kB", screen=myScreen)
      janit.time.sleep(2)
    yield '' #press enter
  elif args[0] == "messages":
    yield 'dmesg -w'
  elif args[0] == "temperature":
    yield '''getTemp () {
    for zone in `ls /sys/class/thermal/ | grep thermal_zone`
    do
      echo -n "`cat /sys/class/thermal/$zone/type`: "
      echo `cat /sys/class/thermal/$zone/temp | sed "s/\(.\)..$/.\\1°C/"`
    done
    }

    getProcesses() {
      top -b -n 1 | head -n 12  | tail -n 6
    }

    update () {
      while :
      do
        clear
        getTemp
        echo -e "\nTop 5 CPU hogs:"
        getProcesses
        sleep 5
      done
    }


    update'''.replace('    ', '') #remove the nice looking indent
  
def _dirtyData():
  lines = open('/proc/meminfo').readlines()
  for line in lines:
    if line.startswith('Dirty:'):
      return(int(line.split(' ')[-2]))
    
def tab_watch(args):
  return ['watch sync', 'watch messages', 'watch temperature']
