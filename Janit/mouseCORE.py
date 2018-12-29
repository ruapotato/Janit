
downClick = []
def click(x=0,y=0, right=False):
  global downClick
  global highlights
  if 'M' in y:
    keyDown = True
  else:
    keyDown = False
  y = y[:-2]
  
  
  if keyDown:
    if downClick == []:#bug fix for Konsole
      downClick = [x,y]
      debug(f'{x} {y} key Down', Level=2)
    else:
      return 
  else:
    if downClick == [x,y]:
      #clicked
      highlights = []
      updateDisplay(rerender=True)
      #updateDisplay(interfaceOnly=True,  rerender=True)
      debug(f'Cliked {x} {y}', Level=1) 
    elif downClick != []:
      #drug
      debug(f'Drag from {downClick[0]} {downClick[1]} to {x} {y}', Level=2)
      highlight([[downClick[0],downClick[1]],[x,y]])
      #copyClip("Test")
    downClick = []
  if right:
    debug(f'{x} {y} right cliked', Level=2)

#range = [[x1,y1],[x2,y2]]
def highlight(newRange):
  global highlights
  #TODO ... a lot. multi line, copy backwards, etc
  size = int(newRange[0][0]) - int(newRange[1][0])
  
  startY = int(newRange[0][1]) - 1
  startX = int(newRange[0][0]) - 1
  
  #TODO do in loop per line
  text = stdscr.instr(startY, startX, abs(size))
  highlights.append([startY,startX,size])
  
  copyClip(str(text)[1:])
  debug(str(text), Level=2)
  
  #orgText = stdscr.instr(fishyx[0], fishyx[1], 3)
def copyClip(text, middleMouse=True):
  if middleMouse:
    cmd='echo ' + text.strip() + '| xclip'
  else: #ctrl+c/ctrl+v
    cmd='echo ' + text.strip() + '| xclip -selection c'
  return subprocess.check_call(cmd, shell=True)
