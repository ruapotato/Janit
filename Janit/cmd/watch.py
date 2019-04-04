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
  
def _dirtyData():
  lines = open('/proc/meminfo').readlines()
  for line in lines:
    if line.startswith('Dirty:'):
      return(int(line.split(' ')[-2]))
    
def tab_watch(args):
  return ['watch sync', 'watch messages']
