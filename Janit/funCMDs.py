####################Starting with the most important##############################
def freethefish(args):
  global stdscr
  global fishRest
  #TODO have fish exit screen clean, wait and re-enter.
  #TODO start fish in randint place
  termSize = stdscr.getmaxyx()
  fishyx = [int(termSize[0]/2),0]
  oldFishyx = fishyx
  fishText = "><>"
  orgText = ""
  fishRest = False
  
  while RUNNING and not fishRest:
    #debug("Fish status: " + str(fishRest), Level=3)
    yx = stdscr.getyx()
    
    if orgText != "":
      
      #debug("Moving to: " + str(oldFishyx))
      stdscr.move(oldFishyx[0], oldFishyx[1])
      stdscr.addstr(orgText)
      #debug("added: " + str(orgText))

    orgText = stdscr.instr(fishyx[0], fishyx[1], 3)
    #debug(orgText)
    #debug(fishyx)
    
          
    stdscr.move(fishyx[0], fishyx[1])
    stdscr.addstr(fishText)
    
    oldFishyx = [fishyx[0], fishyx[1]] #Why The Fuck can't I put: oldFishyx = fishyx ???
    ###move fish
    direction = random.randint(1,3)
    if direction == 2 and fishyx[0] < termSize[0] -5:
      fishyx[0] = fishyx[0] + 1 
    if direction == 3 and fishyx[0] > 2:
      fishyx[0] = fishyx[0] - 1
    #move forward
    if fishyx[1] < termSize[1] - 2:
      fishyx[1] = fishyx[1] + 1
    #fish at end of screen.. sleep and reset.
    else:
      #time.sleep(2)
      fishyx = [int(termSize[0]/2),0]
    #update screen
    #debug(yx)
    stdscr.move(yx[0], yx[1])
    stdscr.refresh()
    #sleep
    time.sleep(.5)


def stopthefish(args):
    global fishRest
    debug("Fish status change: " + str(fishRest), Level=3)
    fishRest = True
