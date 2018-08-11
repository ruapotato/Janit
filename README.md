janit is a Multiplexer and a “command-line environment” (Yep... I made that up) . It gives you access to a proper menu/target based interface (EX: entering /path/to/potato.mp4, should give you a list of programs that can run mp4s) and is meant to be run along side xinit (x11) or Weston (Wayland) or Lavinder (Old x11 project)… Or over ssh or as just cuz.

Oh, and GPL3
By David Hamner

Want it?
git clone https://hackersgame@bitbucket.org/hackersgame/janit.git


Install dependency is pyte, readchar, curses
  pip install pyte # Or install my patched version (better support for w3m) git clone https://github.com/ruapotato/pyte
  pip install readchar

you may also want to link janit.py to /usr/bin/janit (sudo ln -s /path/to/janit.py /usr/bin/janit)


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
