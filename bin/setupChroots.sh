#!/bin/bash
cd "$(dirname "$0")"
for chrootDir in `ls /chroots`
do
  for mountThing in /dev/ /dev/pts /dev/shm /proc /sys /tmp /run
  do
    mount --rbind $mountThing /chroots/$chrootDir$mountThing
  done
done

