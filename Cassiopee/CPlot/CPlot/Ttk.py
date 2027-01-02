import sys
import tkinter as TK

ttk = None
try: import tkinter.ttk as ttk  # Comment for a pure Tk interface
except: pass

# Theme colors
BACKGROUNDCOLOR = '#FFFFFF' # background color
FOREGROUNDCOLOR = '#000000' # font color

HIGHLIGHTCOLOR = '#007AFF' # entry and text box ring color (focus)
HIGHLIGHTBACKGROUND = '#808080' # entry and text box ring color (unfocus)
HIGHLIGHTTHICKNESS = 1.

# Icon light (0) or dark (1) - deduced from theme colors
ICONMODE = 0

#=================================================================
# Install themes shipped with CPlot
#=================================================================
def installLocalThemes(win):
    try:
        import os
        import KCore.Dist as Dist
        folder = os.path.join(Dist.getInstallPath(), 'CPlot')
        win.call("lappend", "auto_path", "[%s]"%folder + "/themes")
        win.eval("source %s/themes/pkgIndex.tcl"%folder)
        #win.call("package", "require", "Img")
        win.call("package", "require", "Tk", "8.5")
    except: pass

# Themes that can be loaded dynamically
dynamicThemes = {
    "aquativo": "aquativo.tcl",
    "arc": "arc.tcl",
    "black": "black.tcl",
    #"blue": "blue.tcl",
    "breeze": "breeze.tcl",
    "clearlooks": "clearlooks.tcl",
    #"elegance": "elegance.tcl",
    "equilux": "equilux.tcl",
    "itft1": "itft1.tcl",
    #"keramik": "keramik.tcl",
    #"plastik": "plastik.tcl",
    "radiance": "radiance.tcl",
    #"scid": "scid.tcl",
    "smog": "smog.tcl",
    "ubuntu": "ubuntu.tcl",
    "winxpblue": "winxpblue.tcl",
    #"forest": "forest-dark.tcl"
}

#=================================================================
# Get available ttk themes
#=================================================================
def getAvailableThemes():
    if ttk is None: return ['default']
    themes = set(ttk.Style().theme_names())
    # Add dynamic themes
    for k in dynamicThemes.keys(): themes.add(k)
    return list(sorted(themes))

#================================================================
# Set custom theme if possible, otherwise try default ones
#================================================================
def setTheme(myTheme, masterWin, GENERALFONT, FRAMEFONT):
    if ttk is None: return
    if myTheme == "None": myTheme = "clearlooks"  # no pref set
    # Check dynamic themes first
    if myTheme in dynamicThemes.keys():
        from pathlib import Path
        import KCore.Dist as Dist
        folder = Path(Dist.__file__).resolve().parents[1] / "CPlot"
        themeFolder = folder / "themes" / myTheme
        if themeFolder.is_dir():
            try: # if already loaded
                masterWin.call(
                    "lappend",
                    "auto_path",
                    str(themeFolder)
                )
                masterWin.call(
                    "source",
                    str(themeFolder / dynamicThemes[myTheme])
                )
            except: pass
            ttk.Style().theme_use(myTheme)
            createStyles(GENERALFONT, FRAMEFONT)
            return

    # Then check default themes
    defaultThemes = ttk.Style().theme_names()
    if not defaultThemes: return None
    if myTheme in defaultThemes: ttk.Style().theme_use(myTheme)
    else: ttk.Style().theme_use(defaultThemes[0])
    createStyles(GENERALFONT, FRAMEFONT)

#=============================================================
# Create specific styles
#=============================================================
def getColorHex(win, color):
    try: r, g, b = win.winfo_rgb(color) # 16-bit values
    except (TK.TclError, ValueError): return str(color)

    r, g, b = (max(0, min(255, round(v / 257))) for v in (r, g, b)) # 8-bit values
    return '#%02X%02X%02X'%(r, g, b)

def getIconMode(bg, fg):
    if bg[0] != "#" or fg[0] != "#": return 0 # default

    r, g, b = int(bg[1:3],16), int(bg[3:5],16), int(bg[5:7],16)
    intensityBackground = 0.299*r + 0.587*g + 0.114*b

    r, g, b = int(fg[1:3],16), int(fg[3:5],16), int(fg[5:7],16)
    intensityForeground = 0.299*r + 0.587*g + 0.114*b

    if intensityBackground > intensityForeground:
        return 0
    else:
        return 1

def createStyles(GENERALFONT, FRAMEFONT):
    if ttk is None: return
    global BACKGROUNDCOLOR, FOREGROUNDCOLOR, HIGHLIGHTCOLOR, HIGHLIGHTBACKGROUND, ICONMODE

    style = ttk.Style()

    # Get theme colors
    ret = style.lookup('TFrame', 'background')
    if ret != "": BACKGROUNDCOLOR = str(ret)
    ret = style.lookup('TFrame', 'foreground')
    if ret != "": FOREGROUNDCOLOR = str(ret)
    ret = style.lookup('TButton', 'bordercolor', ["!focus"])
    if ret != "": HIGHLIGHTBACKGROUND = str(ret)
    ret = style.lookup('TEntry', 'bordercolor', ["focus"])
    if ret != "": HIGHLIGHTCOLOR = str(ret)

    # Translate color to hex
    win = style.master
    BACKGROUNDCOLOR = getColorHex(win, BACKGROUNDCOLOR)
    FOREGROUNDCOLOR = getColorHex(win, FOREGROUNDCOLOR)
    HIGHLIGHTCOLOR = getColorHex(win, HIGHLIGHTCOLOR)
    HIGHLIGHTBACKGROUND = getColorHex(win, HIGHLIGHTBACKGROUND)

    # Reset highlight color to default value if necessary
    if HIGHLIGHTCOLOR in (BACKGROUNDCOLOR, FOREGROUNDCOLOR, HIGHLIGHTBACKGROUND):
        HIGHLIGHTCOLOR = '#007AFF'

    # Deduce icon style (light or dark)
    ICONMODE = getIconMode(BACKGROUNDCOLOR, FOREGROUNDCOLOR)

    # Set all fonts
    style.configure('.', font=GENERALFONT)

    # K1 LabelFrameStyle
    style.configure("K1.TLabelframe.Label", font=FRAMEFONT)
    # K1 Scale Style
    style.configure("Horizontal.K1.TScale", showvalue=0, borderwidth=1)
    # Sunken Button Style
    style.configure("SUNKEN.TButton", relief=TK.SUNKEN)
    # Raised Button Style
    style.configure("RAISED.TButton", relief=TK.RAISED)
    # Iconic button
    style.configure("ICONIC.TButton", borderwidth=0, relief=TK.FLAT)
    # Radiobutton of left menu
    style.configure("MENU.TRadiobutton", relief=TK.GROOVE)
    # ScrollBar with width
    style.configure("Vertical.TKTREE.TScrollbar", width=10)
    style.configure("Horizontal.TKTREE.TScrollbar", width=10)
    # Red bg button#117864
    style.configure("RED.TButton", foreground='red')
    # Green bg button
    style.configure("GREEN.TButton", foreground='#117864')

#===========================================================
# Set global style and create specific styles
#===========================================================
def _setThemeDefaults(kwargs):
    if 'bd' not in kwargs and 'borderwidth' not in kwargs:
        kwargs['bd'] = 2.
    if 'bg' not in kwargs and 'background' not in kwargs:
        kwargs['bg'] = BACKGROUNDCOLOR
    if 'fg' not in kwargs and 'foreground' not in kwargs:
        kwargs['fg'] = FOREGROUNDCOLOR
    if 'insertbackground' not in kwargs:
        kwargs['insertbackground'] = HIGHLIGHTCOLOR
    if 'highlightbackground' not in kwargs:
        kwargs['highlightbackground'] = HIGHLIGHTBACKGROUND
    if 'highlightcolor' not in kwargs:
        kwargs['highlightcolor'] = HIGHLIGHTCOLOR
    if 'highlightthickness' not in kwargs:
        kwargs['highlightthickness'] = HIGHLIGHTTHICKNESS
    if 'relief' not in kwargs:
        kwargs['relief'] = TK.FLAT

def setStyle(GENERALFONT, FRAMEFONT):
    if ttk is None: return
    # for windows : xpnative, vista, winnative
    myStyle = 'xpnative'
    # for linux : clearlook, aquativa, arc
    #myStyle = 'default'
    available = ttk.Style().theme_names()
    # Custom theme
    if myStyle in available:
        ttk.Style().theme_use(myStyle)
    # Custom styles
    createStyles(GENERALFONT, FRAMEFONT)

def LabelFrame(*args, **kwargs):
    if ttk is None: return TK.LabelFrame(*args, **kwargs)
    else:
        style = 0
        if 'font' in kwargs:
            style = 1; kwargs.pop('font', None)
        l = ttk.LabelFrame(*args, **kwargs)
        if style == 1: l.configure(style="K1.TLabelframe")
        return l

def Frame(*args, **kwargs):
    if ttk is None: return TK.Frame(*args, **kwargs)
    else: return ttk.Frame(*args, **kwargs)

def Button(*args, **kwargs):
    if ttk is None: return TK.Button(*args, **kwargs)
    else:
        style = 0
        if 'padx' in kwargs:
            kwargs.pop('padx', None)
            kwargs.pop('pady', None)
            style = 1
        if 'borderwidth' in kwargs:
            kwargs.pop('borderwidth', None)
            style = 1
        b = ttk.Button(*args, **kwargs)
        if style == 1: b.configure(style="ICONIC.TButton")
        return b

# classic TK button with theme background color (toolbar only)
def Button2(*args, **kwargs):
    # On macOS, Aqua ignores the background of classic Tk buttons
    # Use a flat ttk.Button that lets the parent background show through
    if ttk is not None and sys.platform == 'darwin' and 'image' in kwargs:
        # Drop options invalid for ttk.Button
        for opt in ('borderwidth', 'bg', 'background', 'compound'): kwargs.pop(opt, None)

        # Initialize Toolbar.TButton style
        img = kwargs['image']
        style = ttk.Style()
        w, h = kwargs.pop('width', 0), kwargs.pop('height', 0)
        name = 'Toolbar%dx%d.TButton'%(w, h)
        layoutspec = [('Toolbar.fill', {'sticky': 'nswe', 'children': [
                      ('Button.label', {'sticky': 'nswe'})]})]

        # Convert requested width/height to padding (exact pixel size)
        padding = ''
        if w > img.width() or h > img.height():
            # pad the button out to the requested pixel size, icon centered
            dw = max(0, w - img.width()); dh = max(0, h - img.height())
            padding = (dw//2, dh//2, dw - dw//2, dh - dh//2)
            layoutspec = [('Toolbar.fill', {'sticky': 'nswe', 'children': [
                          ('Button.padding', {'sticky': 'nswe',
                                              'children': [('Button.label', {'sticky': 'nswe'})]})]})]

        # Static style options
        style.configure(name, background=BACKGROUNDCOLOR, padding=padding)
        style.map(name, background=[('active', HIGHLIGHTCOLOR),
                                    ('pressed', HIGHLIGHTCOLOR)])

        # Clone default fill element (aqua's native fill ignores style colors)
        if 'Toolbar.fill' not in style.element_names():
            style.element_create('Toolbar.fill', 'from', 'default', 'fill')

        # Apply layout options
        style.layout(name, layoutspec=layoutspec)

        B = ttk.Button(*args, **kwargs)
        B.configure(style=name)
        return B

    B = TK.Button(*args, **kwargs)
    B.config(bg=BACKGROUNDCOLOR)
    return B

def configButton(B, color):
    if ttk is None:
        B.config(bg=color)
        B.config(activebackground=color)

def OptionMenu(*args, **kwargs):
    if ttk is None: return TK.OptionMenu(*args, **kwargs)
    else:
        # add default arg
        largs = (args[0],args[1],None)+args[2:]
        o = ttk.OptionMenu(*largs, **kwargs)
        o["menu"].config(bg=BACKGROUNDCOLOR, fg=FOREGROUNDCOLOR)
        return o

# Si ttk, renvoie une combobox avec accelerateur clavier
def Combobox(*args, **kwargs):
    if ttk is None: # process args here
        raise ValueError('No comboxbox.')
    else:
        return ComboboxAuto(*args, **kwargs)

def superOptionMenu(F, var, itemList, command,
                    updateCommand1, updateCommand2):
    if ttk is None:
        B = TK.OptionMenu(F, var, *itemList,
                          command=command)
        F.bind('<Enter>', updateCommand1)
    else:
        B = ttk.Combobox(F, textvariable=var,
                         values=itemList,
                         state='readonly', width=10)
        B.bind('<<ComboboxSelected>>', command)
        F.bind('<Enter>', updateCommand2)
    return B

def Scale(*args, **kwargs):
    if ttk is None:
        val = -1
        if 'padx' in kwargs:
            val = kwargs['value']
            kwargs.pop('value', None)
        s = TK.Scale(*args, **kwargs)
        if val > 0: s.set(val)
        return s
    else:
        style = 0
        kwargs.pop('showvalue', None) # transmit in style?
        if 'borderwidth' in kwargs:
            style = 1
            kwargs.pop('borderwidth')
        s = ttk.Scale(*args, **kwargs)
        #if style == 1: s.configure(style="K1.TScale")
        return s

def Checkbutton(*args, **kwargs):
    if ttk is None: return TK.Checkbutton(*args, **kwargs)
    else: return ttk.Checkbutton(*args, **kwargs)

def Entry(*args, **kwargs):
    # classic Tk entry
    _setThemeDefaults(kwargs)
    return TK.Entry(*args, **kwargs)

# Pas de menu specifique en ttk
def Menu(*args, **kwargs):
    if ttk is None: return TK.Menu(*args, **kwargs)
    else:
        M = TK.Menu(*args, **kwargs)
        M.config(bg=BACKGROUNDCOLOR, fg=FOREGROUNDCOLOR)
        return M

def Menubutton(*args, **kwargs):
    if ttk is None: return TK.Menubutton(*args, **kwargs)
    else: return ttk.Menubutton(*args, **kwargs)

def Text(*args, **kwargs):
    # no ttk version of Text
    _setThemeDefaults(kwargs)
    return TK.Text(*args, **kwargs)

def Radiobutton(*args, **kwargs):
    if ttk is None: return TK.Radiobutton(*args, **kwargs)
    else:
        if 'offrelief' in kwargs: kwargs.pop('offrelief')
        if 'selectcolor' in kwargs: kwargs.pop('selectcolor')
        if 'indicatoron' in kwargs: kwargs.pop('indicatoron')
        b = ttk.Radiobutton(*args, **kwargs)
        b.configure(style='MENU.TRadiobutton')
        return b

def selectRadioButton(B):
    if ttk is None: B.select()
    else: B.invoke()

def deselectRadioButton(B):
    if ttk is None: B.deselect()
    else: B.state(["!selected"])

def Label(*args, **kwargs):
    # no ttk version of Label
    return TK.Label(*args, **kwargs, bg=BACKGROUNDCOLOR, fg=FOREGROUNDCOLOR)

def Scrollbar(*args, **kwargs):
    if ttk is None: return TK.Scrollbar(*args, **kwargs)
    else:
        width = 0
        if 'width' in kwargs:
            width = kwargs.get('width', 10)
            kwargs.pop('width')
        b = ttk.Scrollbar(*args, **kwargs)
        #if width != 0: b.configure(style='TKTREE.TScrollbar')
        return b

def Canvas(*args, **kwargs):
    # no ttk version of Canvas
    return TK.Canvas(*args, **kwargs, bg=BACKGROUNDCOLOR, fg=FOREGROUNDCOLOR)

def Toplevel(*args, **kwargs):
    if ttk is None: return TK.Toplevel(*args, **kwargs)
    else:
        t = TK.Toplevel(*args, **kwargs)
        t.config(bg=BACKGROUNDCOLOR)
        return t

# Si ttk, renvoie une listbox avec accelerateur clavier
def Listbox(*args, **kwargs):
    if ttk is None: return TK.Listbox(*args, **kwargs)
    else:
        return ListboxAuto(*args, **kwargs)
        #return TK.Listbox(*args, **kwargs)

# si ttk, renvoie un NoteBook
def NoteBook(F):
    if ttk is None: return TK.Frame(F)
    else: return ttk.Notebook(F)

def raiseButton(B):
    if ttk is None: B.config(relief=TK.RAISED)
    else: B.configure(style='RAISED.TButton')

def sunkButton(B):
    if ttk is None: B.config(relief=TK.SUNKEN)
    else: B.configure(style='SUNKEN.TButton')

def setButtonRed(B):
    if ttk is None: B.config(bg='red')
    else: B.configure(style='RED.TButton')

def setButtonGreen(B):
    if ttk is None: B.config(bg='green')
    else: B.configure(style='GREEN.TButton')

if ttk is not None:
    # Combobox avec accelerateur clavier
    class ComboboxAuto(ttk.Combobox):
        def __init__(self, *args, **kwargs):
            ttk.Combobox.__init__(self, *args, **kwargs)
            self.bind('<KeyRelease>', self.keyRelease)
            self.bind('<Enter>', self.onEnter)
            self.bind('<Leave>', self.onLeave)
            self._searchString = ''

        def onEnter(self, event):
            self.focus_set()
            self._searchString = ''

        def onLeave(self, event):
            self.focus_set()
            self._searchString = ''

        def keyRelease(self, event):
            keysym = event.keysym
            if keysym == 'underscore': keysym = "_"
            values = self['values']
            if len(keysym) == 1: # not code
                key = keysym[0]
                self._searchString += key
                ss = self._searchString
                ss = ss.lower()
                ls = len(ss)

                # Match first chars
                #index = 0
                #for i in values:
                #    if ss <= i[0:ls].lower(): break
                #    index += 1
                #if index >= len(values): index = 0

                # Match any place
                index = 0
                for i in values:
                    if ss in i.lower(): break
                    index += 1
                if index < len(values): self.set(values[index])
            elif keysym == "Right":
                index = self.current()
                index += 1
                if index >= len(values): index = 0
                self.set(values[index])
            elif keysym == "Left":
                index = self.current()
                index -= 1
                if index < 0: index = len(values)-1
                self.set(values[index])
            elif keysym == "Return":
                self._searchString = ''
            elif keysym == "Escape":
                self._searchString = ''
            elif keysym == "Delete":
                self._searchString = ''
            elif keysym == "BackSpace":
                ls = len(self._searchString)
                if ls > 0: self._searchString = self._searchString[0:ls-1]
                else: self._searchString = ''
                #print(self._searchString)

    # Listbox avec accelerateur clavier
    class ListboxAuto(TK.Listbox):
        def __init__(self, *args, **kwargs):
            TK.Listbox.__init__(self, *args, **kwargs)
            TK.Listbox.config(self, bg=BACKGROUNDCOLOR, fg=FOREGROUNDCOLOR)
            self.bind('<KeyRelease>', self.keyRelease)
            self.bind('<Enter>', self.onEnter)
            self.bind('<Leave>', self.onLeave)
            self.bind('<<ListboxSelect>>', self.onSelect)
            self._searchString = ''

        def onEnter(self, event):
            self.focus_set()
            self._searchString = ''

        def onLeave(self, event):
            self.focus_set()
            self._searchString = ''

        def onSelect(self, event):
            self.focus_set()
            self._searchString = ''

        def keyRelease(self, event):
            keysym = event.keysym
            if keysym == 'underscore': keysym = "_"
            values = self.get(0, TK.END)

            if len(keysym) == 1: # not code
                key = keysym[0]
                self._searchString += key
                ss = self._searchString
                ss = ss.lower()
                ls = len(ss)

                # Match first chars
                #index = 0
                #for i in values:
                #    if ss <= i[0:ls].lower(): break
                #    index += 1
                #if index >= len(values): index = 0

                # Match any place
                index = 0
                for i in values:
                    if ss in i.lower(): break
                    index += 1
                if index < len(values): self.see(index)
            elif keysym == "Return":
                self._searchString = ''
            elif keysym == "Delete":
                self._searchString = ''
            elif keysym == "BackSpace":
                ls = len(self._searchString)
                if ls > 0: self._searchString = self._searchString[0:ls-1]
                else: self._searchString = ''
                #print(self._searchString)
