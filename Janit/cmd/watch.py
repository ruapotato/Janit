def watch(args):
  if args[0] == "sync":
    yield 'sync &'
    yield 'watch grep -e Dirty: -e Writeback: /proc/meminfo'
  
  
def tab_watch(args):
  return ['watch sync']
