highlights = []
def draw_menu_part(left_side, right_side, left_side_line=0):
    global output_start
    global input_data
    global menu_showing
    global menu_filter
    global object_of_attention
    global menu_auto_comp
    global bot_line
    global draw_level
    global menu_len_index
    global skip_lines
    global rendered_data
    global out_put_screen
    global highlights
    menu_auto_comp = right_side
    debug("Filter: " + str(menu_filter))
    #debug("menu_auto_comp: " + str(menu_auto_comp))
    term_size = vt_size()
    #yx = stdscr.getyx()


    #setup empty_line
    empty_line = ""
    for jojo in range(0, term_size[1]):
        empty_line = empty_line + " "
    max_len = output_start
    app_list = right_side

    place_holder = ""

    if len(left_side) == 1:
        for shit_i_dont_need in left_side[0]:
            place_holder = place_holder + " "


    #setup size of menu
    if len(app_list) >  max_len:
        menu_size = max_len
    else:
        menu_size = len(app_list)

    #find place to print categorie
    root_menu_line = left_side_line


    #find longest word
    longest = 0
    for menu_item in app_list:
        if len(menu_item) > longest:
            longest = len(menu_item)

    #find longest left Side thing
    left_side_size = 0
    left_side_big_name = ""
    for item in left_side:
        if len(item) > left_side_size:
            left_side_size = len(item)
            left_side_big_name = item

    """
    menu_base = ""
    min_size = len(left_side_big_name + " ") + longest
    #don't shrink menu bash 1/2
    if int(term_size[1]/2) > min_size:
      min_size = int(term_size[1]/2)

    for i in range(0, len(left_side_big_name + " ") + min_size):
      if len(menu_base) >= 5:
        break
      menu_base = menu_base + " "
    """

    #menu_filter[1]
    draw_main_menu = ""
    adjusted_index = 0


    for menu_len_index in range(0, menu_size + 1):
        draw_index = bot_line-draw_level-menu_len_index
        if draw_index > term_size[0] -2 or draw_index < 3:
            #this is bad...
            time.sleep(.0001) #I don't know why we need to sleep...
            return
        try:
            pass#vtMove(draw_index, 0)
            #debug("NOT :) Crit error drawing menu at index: " + str(draw_index), Level=2)
        except Exception:
            debug("Crit error moving to index: " + str(draw_index), Level=2)
            continue
        #draw base
        """
        try:
          vt_write(color_as_vt('white','blue',False) + empty_line)
        except Exception:
          debug("Crit error drawing menu at index: " + str(draw_index), Level=2)
          return
        """
        #draw text
        #vtMove(draw_index, 0)

        #mark term space used
        skip_lines.append(draw_index)
        try:
            rendered_data[out_put_screen][draw_index] = []
        except Exception:
            pass


        if len(left_side) == 1:
            if adjusted_index == root_menu_line:
                draw_main_menu = left_side_big_name
            else:
                draw_main_menu = place_holder
        elif adjusted_index < len(left_side):
            draw_main_menu = leftSide[adjusted_index]
        try:
            menu_text = draw_main_menu + " " + app_list[adjusted_index]
        except Exception:
            continue
        #vt_write(color_as_vt('white','blue',False) + menu_text)
        #stdscr.addstr(menu_text,curses.color_pair(menuColor))
        adjusted_index = adjusted_index + 1

def update_display(**kwargs):
    global screen_thread
    global call_back_display
    global display_callback_args

    if screen_thread == "":
        #kick of thread for the first time
        debug("New display_thread", Level=-1)
        screen_thread = threading.Thread(target=update_display_core, kwargs=(kwargs))
        screen_thread.start()
        return

    #check if we are still running a update
    if not screen_thread.isAlive():
        debug("New display_thread", Level=-1)
        screen_thread = threading.Thread(target=update_display_core, kwargs=(kwargs))
        screen_thread.start()
    else:
        #Tell current thread to call itself back
        if display_callback_args != {}:
            for key in kwargs:
                if key not in display_callback_args.keys():
                    display_callback_args[key] = kwargs[key]
        else:
            display_callback_args = kwargs #TODO add append new args as we go..
        call_back_display = True
        debug("Skipped update_display!... callback setup " + str(list(display_callback_args.keys())), Level=1)





#setting interface_only to true will only update the menu. Not the bash session.
#callback is only used if update_display is called before update is done
#rerender resets displayed buffer (forcing all chars to have changed)
#interface_only skips updating stdout

def update_display_core(pop=False, rerender=False, std='out', interface_only=False, callback=False, show_auto_complete=True, age=0):
    pass
    return #TODO rename to repaint_display for switching TTYs


    global output_data
    global rendered_data
    global out_put_screen
    global output_start
    global input_data
    global menu_showing
    global menu_filter
    global object_of_attention
    global MENU_CAN_RUN
    global screens
    global TTYReady
    global input_index
    global can_complete
    global call_back_display
    global display_callback_args
    global skip_lines
    global bot_line
    global draw_level
    global menu_len_index
    global drawing
    global command_text
    global prompt_index
    global max_input_size
    global inputline
    global input_offset
    global do_resize
    global old_term_size
    global term_size
    global prompt_txt
    global role
    global open_windows
    global WM
    global CLICK_MAP
    global force_while_loop
    global c
    global render_where
    global non_active_tty

    new_click_map = []

    if drawing:
        debug("Critical Error, Some other display thread running", Level=2)
        return
    drawing = True



    if callback:
        display_callback_args = {}

    debug("CALLED UPDATE", Level=-1)
    #vt_save_cursor()
    #vt_cursor_off()

    #Don't refresh while resizing
    term_size = vt_size()
    if old_term_size != term_size:
        #vt_write(color_as_vt('white','white',False))
        ##vt_clear()
        #resizing, wait
        debug("Waiting for resize", Level=-1)
        time.sleep(.5)
        old_term_size = term_size
        update_display(**display_callback_args)
    old_term_size = term_size

    #yx = stdscr.getyx()

    if pop:
        input_data.pop(-1)

    if rerender == True and len(rendered_data) > out_put_screen:
        pass
        #rendered_data[out_put_screen] = []



    #setup empty_line
    empty_line = ""
    for jojo in range(0, term_size[1]):
        empty_line = empty_line + " "



    #level of printing
    draw_level = 0
    max_level = term_size[0] - 5
    bot_line = output_start + 2


    ##########display input line
    #stdscr.move(inputline, 0)
    #vt_move(inputline,0)
    #vt_write(color_as_vt('white','black',False) + prompt_txt)
    #stdscr.addstr(prompt_txt,curses.color_pair(promptColor))
    #make menu clickable
    new_click_map.append([(inputline, 0), (inputline, 3), "toggle_menu"])

    display_text = ""
    for line_index in range(0, int(len(command_text) / max_input_size) + 1):
        #debug("Index: " + str(line_index))
        display_text = display_text + command_text[(line_index -1 )* max_input_size:line_index * max_input_size] + "\n"



    display_text = display_text + command_text[line_index* max_input_size:]
    display_text = display_text.strip('\n')


    #find len to end of prompt from command
    dead_space = term_size[1] - prompt_index - len(display_text.split("\n")[-1]) - 1
    #create spaces to dispaly for empty space to the end of the prompt
    dead_spaceText = ""
    for yoyo_geeee in range(0, dead_space + 1):
        dead_spaceText = dead_spaceText + " "



    #adjust inputline (if we have a long input line)
    adjusted_input_line = inputline - len(display_text.split("\n")) + 1

    level = 1

    #write command to prompt
    for line in display_text.split("\n"):
        try:
            #FIXING... TODO WORKING
            #vtMove(adjusted_input_line, prompt_index)
            #stdscr.move(adjusted_input_line, prompt_index)
            #vt_write(line + dead_spaceText)
            #stdscr.addstr(line + dead_spaceText,curses.color_pair(promptColor))
            adjusted_input_line = adjusted_input_line + 1
        except Exception as e:
            #something went wrong drawing
            continue

    #update input_index
    input_index = (inputline, prompt_index + len(display_text.split("\n")[-1]) + input_offset)





    #############display top bar
    focus_name = ""
    secondary_atribute = ""
    topbar_display = ""
    if len(object_of_attention) > 1:
        #first target
        focus_name = object_of_attention[0][1]
        secondary_atribute = ""
        for obj in object_of_attention:
            if obj[1] == focus_name:
                secondary_atribute = secondary_atribute + obj[0] + ' '



    #TODO limit string_to_display to term size
    else:
        focus_name = ""
        secondary_atribute = ""
    #try reading form out_put_screen #TODO just check if screens[out_put_screen] is ready
    try:
        debug("###############: " + str(dir(screens[out_put_screen]))) #TODO create less spam (in log) for test
    except Exception:
        debug("Screen not ready...", Level=2)
        TTYReady = False
        rerender = False
        drawing = False
        return

    display_raw = str(out_put_screen) + "|" + focus_name + " " + secondary_atribute + " "
    #find number of unused spaces (for nice clean output)
    number_free = term_size[1] - len(display_raw)
    empty_part = ""
    if number_free < 0:
        focus_name = focus_name[abs(number_free):]
        empty_part = ""
    else:
        for fish_man in range(0, number_free):
            empty_part = empty_part + " "


    #topbar_display = display_raw + empty_part
    topbar_display = display_raw + empty_part
    #draw bar
    #vt_move(0,0)
    #vtWrite(topbar_display)
    #stdscr.move(0, 0)
    #stdscr.addstr(topbar_display,curses.color_pair(topColor))










    #########display autocomp
    if not show_auto_complete or can_complete == [] or input_focus == "bash":
        skip_lines = []
    else:
        skip_lines = []
        #debug("FUCK " + str(can_complete), Level=2)
        max_level = term_size[0] - 5
        bot_line = output_start + 2
        #debug(output_start, Level=2)
        #debug(max_level, Level=2)
        #debug(can_complete, Level=2)
        for autocomp in can_complete:
            index = autocomp[0]
            text = autocomp[1]

            #trim text if it is too big
            if len(text) > term_size[1] - prompt_index:
                #cut down to term size
                text = text[-term_size[1] + prompt_index:]
                #add ... to start
                #text = "..." + text[3:]

            #text = "place_holder"
            #draw

            #vtMove(bot_line-draw_level,0)
            #t_write(color_as_vt('white','magenta',False) + empty_line)
            #vtMove(bot_line-draw_level,index)
            #vt_write(text)

            #make as skip...`
            skip_lines.append(bot_line-draw_level)
            #update rendered_data if we can...
            try:
                rendered_data[out_put_screen][bot_line-draw_level] = []
            except Exception:
                pass
            draw_level = draw_level + 1
            if draw_level > max_level:
                break



    #########display menu if needed
    if menu_showing:
        #setup menubackgound
        """
        menu_base = ""
        for potato in range(0, int(term_size[1]/2)):
          menu_base = menu_base + " "
        """
        #if ... show default Applications
        if menu_filter[0] == 'Applications':
            if menu_filter[1] == "":
                menu_size = len(main_menu_categories)
                for menu_len_index in range(0, menu_size):
                    draw_index = bot_line-draw_level-menu_len_index
                    if draw_index < 1:
                        break
                    #TODO fix this crash right...
                    try:
                        pass#vtMove(draw_index, 0)
                    except Exception:
                        debug("Critical Error debug info <draw_index>: " + str(draw_index), Level=2)
                        continue
                    #draw base
                    #vt_write(color_as_vt('white','blue',False) + empty_line)
                    #stdscr.addstr(empty_line,curses.color_pair(menuColor))
                    #draw text
                    #vtMove(draw_index, 0)
                    #adjusted_index = abs((output_start - menu_size) - draw_index)
                    #debug(adjusted_index)
                    #vtWrite(list(mainMenuCategories[menu_len_index].keys())[0])
                    #stdscr.addstr(list(mainMenuCategories[menu_len_index].keys())[0],curses.color_pair(menuColor))

                    #mark term space used
                    skip_lines.append(draw_index)
                    try:
                        rendered_data[out_put_screen][draw_index] = []
                    except Exception:
                        pass


            elif menu_filter[1] in main_menu_cat_list:
                categories_to_show = []
                app_list = []
                for tmp_cat in main_menu_categories:
                    if list(tmp_cat.keys())[0] == menu_filter[1]:
                        #debug("Yo: " + str(tmp_cat[menu_filter[1]]))
                        categories_to_show = categories_to_show + (tmp_cat[menu_filter[1]])

                for known_categorie in categories_to_show:
                    if known_categorie in application_categories:
                        app_list = app_list + applicationCategories[known_categorie]
                #app_list "should" have a list of apps of type Application. and be of a categorie in categories_to_show
                max_len = output_start

                x = 0
                root_menu_line = 0
                for find_line_index in main_menu_categories:
                    if list(find_line_index.keys())[0] == menu_filter[1]:
                        root_menu_line = x
                        break
                    x = x + 1
                root_menu_line = len(main_menu_categories) - root_menu_line
                root_menu_line = output_start - root_menu_line

                drawMenuPart([menu_filter[1]],app_list, left_side_line=root_menu_line)


            elif menu_filter[1] in list(desktop_applications.keys()):
                menu_size = len(main_menu_categories)
                if MENU_CAN_RUN != "":
                    #draw text
                    #vtMove(bot_line-draw_level, 0)
                    #vt_write(menu_can_run)
                    #stdscr.addstr(menu_can_run,curses.color_pair(menu_color))

                    #mark term space used
                    skip_lines.append(bot_line-draw_level)
                    try:
                        rendered_data[out_put_screen][bot_line-draw_level] = []
                    except Exception:
                        pass

        elif menu_filter[0] == 'Type':
            #check if we have a app that can handle whatever type.
            name = "Error: "
            app_list = [menu_filter[1]]
            if menu_filter[1] in list(application_by_type.keys()):
                app_list = applicationByType[menu_filter[1]]
                name = [menu_filter[1]]

            draw_menu_part(name, app_list)


    CLICK_MAP = new_click_map
    #########################MAIN STDOUT
    printing = True
    text_index = -1
    #line_index = output_start
    screen_offset = output_start
    input_dataMaxIndex = output_start - len(input_data)

    screen_we_displayed = [[]]
    lines = term_size[0] - 2
    rows = term_size[1]

    #used for non active ttys
    last_used_inactive_color = "magenta"
    color_order = ['blue','red','green','magenta']
    tmp_color = last_used_inactive_color
    #####################################################
    ############### Print Bash Stuff ####################
    #####################################################


    #renderwhere example:
    #[[screen1, start_line, startcol, num_lines, num_col],
    #[screen2, start_line, startcol, num_lines, num_col]]
    vt_lines = [''] * term_size[0]
    for part in []:#render_where:
        active = part[0] == out_put_screen
        debug("Render " + str(part) + " active=" + str(active), Level=1)

        try:
            #lol
            #debug(str(part[0]) + " " + str(len(output_data)), Level=2)
            if len(output_data) < int(part[0]) - 1:
                debug('TTYs not ready...', Level=2)
                TTYReady = False
                rerender = False
                drawing = False
                return
            if (output_data[part[0]] != "" and TTYReady and not interface_only) or rerender:
            #if (output_data[out_put_screen] != "" and rendered_data[out_put_screen] != output_data[out_put_screen] and TTYReady and not interface_only) or rerender:
                #old_data = read_screen()

                for l in range(part[1], part[1] + part[3]):
                    relative_line = l - part[1]
                    screen_we_displayed.append([])
                    if l+1 in skip_lines:
                        continue
                    use_blank_space = False
                    r=0
                    line_vt = ""
                    last_used_color = {}

                    for r in range(part[2], part[2] + part[4]):
                        relative_col = r - part[2]
                        if not use_blank_space:
                            char = output_data[part[0]][relative_line][relative_col].data
                            bg_color = output_data[part[0]][relative_line][relative_col].bg ##TODO support this.. curses color_pairs kinda suck
                            fg_color = output_data[part[0]][relative_line][relative_col].fg
                            bold = output_data[part[0]][relative_line][relative_col].bold
                        else:
                            char = " "
                            bg_color = "white" ##TODO support this.. curses color_pairs kinda suck
                            fg_color = "default"
                            bold = False

                        #swich colors if tty is not active
                        if not active:
                            #find next color to use
                            if color_order.index(last_used_inactive_color) + 1 >= len(color_order):
                                bg_color = color_order[0]
                            else:
                                bg_color = color_order[color_order.index(last_used_inactive_color) + 1]
                            #bg_color = "blue"
                            tmp_color = bg_color
                            fg_color = "white"

                        #build clean dispaly data
                        clean_dic = {}
                        #clean_dic['char'] = char
                        clean_dic['bg_color'] = bg_color
                        clean_dic['fg_color'] = fg_color
                        clean_dic['bold'] = bold


                        if not last_used_color == clean_dic:
                            vt_lines[l] = vt_lines[l] + colorAsVT(clean_dic['fg_color'],clean_dic['bg_color'],clean_dic['bold'])
                            last_used_color = clean_dic

                        vt_lines[l] = vt_lines[l] + char
                        #line_vt = line_vt + char

                #for line_index in range(0, len(vt_lines)):
                    #vtMove(line_index + 1, 0)
                    #vtWrite(vt_lines[line_index])

                #save updated display
                #TODO this need updated
                #rendered_data[part[0]] = screen_we_displayed
            else:
                debug("Skipping update", Level=2)
            last_used_inactive_color = tmp_color
        except Exception as e:
            debug("failed to update bashscreen\n" + str(e), Level=2)
            TTYReady = False
            drawing = False
            #callback
            #time.sleep(.1)
            call_back_display = False
            debug("Returning display callback", Level=-1)
            display_callback_args['callback'] = True
            display_callback_args['age'] = age + 1
            display_callback_args['rerender'] = True
            #debug(display_callback_args, Level=2)
            debug("Retrying update...", Level=2)
            update_displayCore(**display_callback_args)


            #update_display(locals())
            #raise(e)




    #update highlights
    for highlight in highlights:
        #[start_y,start_x,size]
        #text = stdscr.instr(highlight[0], highlight[1], abs(highlight[2]))
        #vt_move(highlight[0], highlight[1])
        #vt_write(text)
        pass
        #stdscr.addstr(text,curses.color_pair(highlight_color))
    #push update
    #stdscr.refresh()

    #move back and update
    #vt_cursor_on()
    #vt_restore_cursor()
    if input_focus == 'bash':
        #update cursor
        offset = [0,0]
        for screen_dat in render_where:
            if screen_dat[0] == out_put_screen:
                offset[0] = screen_dat[1]
                offset[1] = screen_dat[2]
        try:
            pass#vtMove(screens[out_put_screen].cursor.y + offset[0] + 1, screens[out_put_screen].cursor.x + offset[1])
        except Exception:
            debug("Critical Error updating cursor.", Level=2)
            #debug((screens[out_put_screen].cursor.y + 1, screens[out_put_screen].cursor.x), Level=2)
    else:
        try:
            #\033[<L>;<C>H
            pass#vtMove(*input_index)
        except Exception:
            pass


    #stdscr.refresh()
    drawing = False
    #check if we already have more data to update
    #sleep for 1frame
    time.sleep(1/60)
    if call_back_display:
        if age > 100:
            debug("_display_thread too old.. restarting", Level=2)
            return
        call_back_display = False
        debug("Returning display callback", Level=-1)
        display_callback_args['callback'] = True
        display_callback_args['age'] = age + 1
        #debug(display_callback_args, Level=2)
        update_displayCore(**display_callback_args)
    else:
        debug("Display Updated. Exiting", Level=-1)
        return





def split(split_str):
    #janit.render_where
    #your render_where is showing... lol
    #[[screen1, start_line, startcol, num_lines, num_col],
    #[screen2, start_line, startcol, num_lines, num_col]]
    #[[1,0,0,int((term_size[0]-2)/2),term_size[1]],
    #[0,int((term_size[0]-2)/2),0,int((term_size[0]-2)/2),term_size[1]]]

    #1 2/3 = split vertical 1 and 2 and horizontal with 3 on the bottom
    #space = split vertical
    #/ = split horizontal

    #reset last display data
    global render_where
    global screens
    global masters


    old_render = render_where
    debug("Old render_where: " + str(old_render), Level=1)
    render_where = []


    #in case we need to change term size
    global last_split
    last_split = split_str

    term_size = vt_size()

    lines,col = term_size[0]-2,term_size[1]

    #0 1/2 becomes [0,1,2]

    #positions = split_str.replace(' ','~').replace('/','~')
    #TTYs = positions.split('~')
    #positions = "~" + positions + "~"

    display_line = lines
    number_horiz = len(split_str.split("/"))
    horiz_size = int(lines/number_horiz)
    position = [0,0]
    for horiz_win in split_str.split("/"):
        #0 1
        number_virt = len(horiz_win.split(' '))
        virt_size = int(col/number_virt)
        #write position
        for tty in horiz_win.split(' '):
            #use tty and info
            data = [int(tty),position[0], position[1],horiz_size, virt_size]
            render_where.append(data)
            debug("Display info: "+ str(data), Level=0)
            position[1] = position[1] + virt_size

        #update position
        position[0] = position[0] + horiz_size
        position[1] = 0

    debug("Updated render_where: " + str(render_where), Level=1)

    #resize ttys
    for screen_data in render_where:
        if len(screens) - 1 < screen_data[0]:
            #TTY is not setup
            debug("SKIPPING ", Level=2)
            continue
        #janit.debug("Data: " + str(screen_data), Level=2)
        debug("Resize Part: " + str((screen_data[3], screen_data[4])), Level=2)
        screens[screen_data[0]].resize(screen_data[3], screen_data[4])
        screens[screen_data[0]].set_margins(screen_data[3], screen_data[4])
        win_size = struct.pack("HHHH", screen_data[3], screen_data[4], 0, 0)
        fcntl.ioctl(masters[screen_data[0]], termios.TIOCSWINSZ, win_size)
        command_text = ""



def vt_clear():
    sys.stdout.write('\033[2J')
    sys.stdout.flush()

def vt_move(l,c):
    pass
    #sys.stdout.write('\033[' + str(int(l) + 1) + ';' + str(int(c) + 1) + 'f')
    #sys.stdout.flush()
#def vt_write(na):
    #debug("BAD VT CALL: " + str(na), Level=2)
def vt_write(vt100):
    try:
        sys.stdout.write(vt100)
        sys.stdout.flush()
    except Exception as E:
        debug("failed write VT\n" + str(E), Level=2)

def vt_size():
    tmp = os.popen('stty size', 'r').read().split()
    return [int(tmp[0]), int(tmp[1])]

def vt_save_cursor():
    vt_write('\033[s')

def vt_restore_cursor():
    vt_write('\033[u')

def vt_cursor_off():
    vt_write('\033[?25l')
    #os.system('setterm -cursor off')

def vt_cursor_on():
    vt_write('\033[?25h')
    #os.system('setterm -cursor on')

def vt_reset_all():
    vt_write('\033c')

def color_as_vt(fg,bg,bold):
    return_vt = ""
    if bold:
        return_vt = return_vt + '\033[1m'
    else:
        return_vt = return_vt + '\033[0m\033[27m'

    if fg == 'black':
        return_vt = return_vt +  '\033[30m'
    if fg == 'red':
        return_vt = return_vt +  '\033[31m'
    if fg == 'green':
        return_vt = return_vt +  '\033[32m'
    if fg == 'yellow':
        return_vt = return_vt +  '\033[33m'
    if fg == 'blue':
        return_vt = return_vt +  '\033[34m'
    if fg == 'magenta':
        return_vt = return_vt +  '\033[35m'
    if fg == 'cyan':
        return_vt = return_vt +  '\033[36m'
    if fg == 'white':
        return_vt = return_vt +  '\033[37m'


    if bg == 'black':
        return_vt = return_vt +  '\033[40m'
    if bg == 'red':
        return_vt = return_vt +  '\033[41m'
    if bg == 'green':
        return_vt = return_vt +  '\033[42m'
    if bg == 'yellow':
        return_vt = return_vt +  '\033[43m'
    if bg == 'blue':
        return_vt = return_vt +  '\033[44m'
    if bg == 'magenta':
        return_vt = return_vt +  '\033[45m'
    if bg == 'cyan':
        return_vt = return_vt +  '\033[46m'
    if bg == 'white':
        return_vt = return_vt +  '\033[47m'

    return return_vt
