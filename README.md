<MTMarkdownOptions output='raw'>

janit is a Multiplexer and a “command-line environment” (Yep... I made that up) . It gives you access to a proper menu/target based interface (EX: entering /path/to/potato.mp4, should give you a list of programs that can run mp4s) and is meant to be run along side xinit (x11) or Weston (Wayland) or Lavinder (Old x11 project)… Or over ssh or as just cuz.

Oh, and GPL3
By David Hamner

Want it?
git clone https://hackersgame@bitbucket.org/hackersgame/janit.git


Install dependency is pyte, readchar, curses
  pip install pyte # Or install my patched version (better support for w3m) git clone https://github.com/ruapotato/pyte
  pip install readchar

you may also want to link janit.py to /usr/bin/janit (sudo ln -s /path/to/janit.py /usr/bin/janit)




Janit:
  Navigation:
    ctrl + left/right to open/change terminal window (That’s the multiplexing part) 
    ctrl + up/down with switch between terminal window and menu system
    The <enter key> from the menu without a command will switch to the Terminal too
 
  Menu system:
    Run an application by entering:  name <tab to auto-complete>
    To see the menu of installed programs hit <tab> without text
      sub-menus can be seen by entering the sub-menu name 
      (the sub-menu names will be ignore when the command is run) 
    To select open window run : \<window name txt><tab to auto-complete> 
    Arrow left/right to switch desktops 

  TopBar:
    Top left number shows which terminal you are using
    Open windows are shown as: \Window1 \Window2 \Window3

  BottomBar: 
    Left in the input side.
    Right shows the virtual desktops (and which is active) 

  Target system;
    From the menu you can enter a path to a file (~ and ./ will be turned into an absolute path) 
      <tab> at this point will show the applications that can run the file type 
      Running a command will now pass the target into the program as an argument 
    Run “done” to unset the target 
    Run “next” to try to toggle to the next alike file.
      Example: a target of: “/home/Data/my Favorite Show/S01/e01.mp4” would become ../e02.mp4
    Run “back” to try to toggle to the previous alike file



Todo:
  Clean exit
    Move a lot of the curses exit stuff to displayUpdateCore
  TTYs share a "rendered" buffer... They need thier own(Not all chars are changed when you switch ttys)
  key up and down (in menu and as history) 
  add target management (ttys will have its own bar to display the name.)
  show apps run more often first (for auto comp) 
  breakout def from janit.py into plugins 

  .desktop with multiple entrys will not load right
  start work on ewmh desktop switcher/window list :)
</MTMarkdownOptions>
