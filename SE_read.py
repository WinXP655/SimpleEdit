import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
from datetime import datetime
import os
import tkinter.font as tkFont
from tkinter import PhotoImage
import tkinter.font as tkFont
import ctypes

class NotepadApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SimpleView")
        self.file_path = None
        self.word_wrap = False
        self.last_search_term = ""

        self.show_toolbar = tk.BooleanVar(value=True)
        self.show_statusbar = tk.BooleanVar(value=True)
        self.word_wrap = tk.BooleanVar(value=False)

        self.default_font = tkFont.nametofont("TkDefaultFont")
        self.default_font.config(family="Microsoft Sans Serif", size=9)

        self.toolbar_frame = tk.Frame(self.root)
        self.toolbar_frame.pack(side=tk.TOP, fill=tk.X)

        self.create_toolbar()

        self.text_area_frame = tk.Frame(self.root)
        self.text_area_frame.pack(expand=True, fill='both')

        self.text_area = tk.Text(self.text_area_frame, wrap=tk.NONE, undo=True)
        self.scrollbar = tk.Scrollbar(self.text_area_frame, command=self.text_area.yview)
        self.text_area.config(yscrollcommand=self.scrollbar.set)

        self.text_area.pack(expand=True, fill='both', side=tk.LEFT)
        self.scrollbar.pack(side=tk.RIGHT, fill='y')

        self.status_bar = tk.Label(self.root, text="New", bd=1, relief=tk.SUNKEN, anchor=tk.W, font=self.default_font, height=1)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X, pady=2)
        
        self.root.minsize(width=320, height=200)

        self.menu = tk.Menu(self.root, font=self.default_font)
        self.root.config(menu=self.menu)

        self.toggle_toolbar()
        self.toggle_statusbar()

        self.icons = self.load_icons()

        self.file_menu = tk.Menu(self.menu, tearoff=0)
        self.menu.add_cascade(label="File", menu=self.file_menu)
        self.add_menu_command(self.file_menu, "Open...", "open", self.open_file, accelerator="Ctrl+O")
        self.file_menu.add_separator()
        self.add_menu_command(self.file_menu, "Exit", "exit", self.exit_app, accelerator="Alt+F4")

        self.edit_menu = tk.Menu(self.menu, tearoff=0)
        self.menu.add_cascade(label="Edit", menu=self.edit_menu)
        self.add_menu_command(self.edit_menu, "Copy", "copy", self.copy, accelerator="Ctrl+C")
        self.edit_menu.add_separator()
        self.add_menu_command(self.edit_menu, "Select All", "select_all", self.select_all, accelerator="Ctrl+A")

        self.view_menu = tk.Menu(self.menu, tearoff=0)
        self.menu.add_cascade(label="View", menu=self.view_menu)
        self.view_menu.add_checkbutton(
            label="Show Toolbar",
            image=self.icons["toolbar"],
            compound=tk.LEFT if self.icons["toolbar"] else None,
            variable=self.show_toolbar,
            command=self.toggle_toolbar,
            accelerator="Alt+T"
        )
        self.view_menu.add_checkbutton(
            label="Show Status Bar",
            image=self.icons["statusbar"],
            compound=tk.LEFT if self.icons["statusbar"] else None,
            variable=self.show_statusbar,
            command=self.toggle_statusbar,
            accelerator="Alt+S"
        )
        self.view_menu.add_separator()
        self.view_menu.add_checkbutton(
            label="Word Wrap",
            image=self.icons["word_wrap"],
            compound=tk.LEFT if self.icons["word_wrap"] else None,
            variable=self.word_wrap,
            command=self.toggle_word_wrap,
            accelerator="Alt+W"
        )

        self.search_menu = tk.Menu(self.menu, tearoff=0)
        self.menu.add_cascade(label="Search", menu=self.search_menu)
        self.add_menu_command(self.search_menu, "Find", "find", self.find, accelerator="Ctrl+F")
        self.add_menu_command(self.search_menu, "Find Next", "find_next", self.find_next, accelerator="F3")

        self.help_menu = tk.Menu(self.menu, tearoff=0)
        self.menu.add_cascade(label="Help", menu=self.help_menu)
        self.add_menu_command(self.help_menu, "Help", "help", self.open_help, accelerator="F1")
        self.add_menu_command(self.help_menu, "About", "about", self.show_about_wrapper, accelerator="Ctrl+F1")

        self.context_menu = tk.Menu(self.root, tearoff=0)

        self.add_menu_command(self.context_menu, "Copy", "copy", self.copy)
        self.context_menu.add_separator()
        self.add_menu_command(self.context_menu, "Select All", "select_all", self.select_all)

        self.bind_shortcuts()

        self.text_area.bind("<Button-3>", self.show_context_menu)

    def load_icons(self):
        icons = {
            "open": "icons/open.png",
            "exit": "icons/exit.png",
            "copy": "icons/copy.png",
            "help": "icons/help.png",
            "find": "icons/find.png",
            "find_next": "icons/find_next.png",
            "about": "icons/about.png",
            "word_wrap": "icons/word_wrap.png",
            "select_all": "icons/select_all.png",
            "toolbar": "icons/toolbar.png",
            "statusbar": "icons/statusbar.png",
            "print": "icons/print.png"
        }

        loaded_icons = {}
        for name, path in icons.items():
            loaded_icons[name] = self.load_icon(path)
        return loaded_icons

    def add_menu_command(self, menu, label, icon_name, command, **kwargs):
        icon = self.icons.get(icon_name)
        menu.add_command(
            label=label,
            image=icon,
            compound=tk.LEFT if icon else None,
            command=command,
            **kwargs
        )

    def load_icon(self, icon_path):
        try:
            return tk.PhotoImage(file=icon_path)
        except Exception as e:
            print(f"Error loading icon: {icon_path} - {e}")
            return None

    def show_context_menu(self, event):
        self.context_menu.post(event.x_root, event.y_root)

    def create_toolbar(self):
        self.toolbar_frame.pack_forget()
        self.toolbar_frame = tk.Frame(self.root)

        icons = {
            "open": "icons/open.png",
            "copy": "icons/copy.png",
            "about": "icons/about.png",
            "exit": "icons/exit.png",
            "help": "icons/help.png",
            "find": "icons/find.png",
            "find_next": "icons/find_next.png",
            "word_wrap": "icons/word_wrap.png",
            "select_all": "icons/select_all.png",
            "toolbar": "icons/toolbar.png",
            "statusbar": "icons/statusbar.png",
            "print": "icons/print.png"
        }

        loaded_icons = {}
        for name, path in icons.items():
            try:
                loaded_icons[name] = tk.PhotoImage(file=path)
            except Exception as e:
                print(f"Error loading icon: {path} - {e}")
                loaded_icons[name] = None

        open_button = tk.Button(
            self.toolbar_frame,
            image=loaded_icons["open"],
            command=self.open_file
        )
        open_button.grid(row=0, column=1, padx=2, pady=2)
        open_button.image = loaded_icons["open"]

        separator1 = tk.Frame(self.toolbar_frame, width=2, bg="gray")
        separator1.grid(row=0, column=4, padx=5, pady=2, sticky="ns")

        copy_button = tk.Button(
            self.toolbar_frame,
            image=loaded_icons["copy"],
            command=self.copy
        )
        copy_button.grid(row=0, column=6, padx=2, pady=2)
        copy_button.image = loaded_icons["copy"]

        separator2 = tk.Frame(self.toolbar_frame, width=2, bg="gray")
        separator2.grid(row=0, column=8, padx=5, pady=2, sticky="ns")

        about_button = tk.Button(
            self.toolbar_frame,
            image=loaded_icons["about"],
            command=self.show_about
        )
        about_button.grid(row=0, column=9, padx=2, pady=2)
        about_button.image = loaded_icons["about"]

        exit_button = tk.Button(
            self.toolbar_frame,
            image=loaded_icons["exit"],
            command=self.exit_app
        )
        exit_button.grid(row=0, column=10, padx=2, pady=2)
        exit_button.image = loaded_icons["exit"]

        self.toolbar_frame.pack(side=tk.TOP, fill=tk.X)

    def bind_shortcuts(self):
        self.root.bind("<Control-o>", lambda event: self.open_file())
        self.root.bind("<Alt-F4>", lambda event: self.exit_app())

        self.root.bind("<Control-c>", lambda event: self.copy())
        self.root.bind("<Control-a>", lambda event: self.select_all())

        self.root.bind("<Alt-t>", lambda event: self.toggle_toolbar())
        self.root.bind("<Alt-s>", lambda event: self.toggle_statusbar())
        self.root.bind("<Alt-w>", lambda event: self.toggle_word_wrap())

        self.root.bind("<Control-f>", lambda event: self.find())
        self.root.bind("<F3>", lambda event: self.find_next())

        self.root.bind("<F1>", lambda event: self.open_help())
        self.root.bind("<Control-F1>", lambda event: self.show_about_wrapper())

        self.root.bind("<Control-Alt-h>", lambda event: self.show_alternative_about())

    def open_file(self):
        file_path = filedialog.askopenfilename(defaultextension=".txt", filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")])
        if file_path:
            self.file_path = file_path
            try:
                with open(file_path, 'r', encoding='utf-8') as file:
                    content = file.read()
                    self.text_area.config(state=tk.NORMAL)
                    self.text_area.delete(1.0, tk.END)
                    self.text_area.insert(tk.END, content)
                    self.text_area.config(state=tk.DISABLED)
                self.update_status_bar()
            except Exception as e:
                messagebox.showerror("Error", f"Could not open file:\n{e}")

    def update_status_bar(self):
        if self.file_path:
            file_size = os.path.getsize(self.file_path)
            status_text = f"{self.file_path} ({file_size} bytes)"
        else:
            status_text = "New"
        self.status_bar.config(text=status_text)

    def exit_app(self):
        self.root.quit()

    def copy(self):
        self.text_area.event_generate("<<Copy>>")

    def find(self):
        search_term = simpledialog.askstring("Find", "Enter text to find:")
        if search_term:
            self.last_search_term = search_term
            index = self.text_area.search(search_term, "1.0", tk.END)
            if index:
                self.text_area.tag_add("found", index, f"{index}+{len(search_term)}c")
                self.text_area.tag_config("found", background="yellow")

    def find_next(self):
        if not self.last_search_term:
            search_term = simpledialog.askstring("Find Next", "Enter text to find next:")
            if not search_term:
                return
            self.last_search_term = search_term

        search_term = self.last_search_term
        current_pos = self.text_area.index(tk.INSERT)

        index = self.text_area.search(search_term, current_pos, tk.END)

        if index:
            end_index = f"{index}+{len(search_term)}c"
            self.text_area.tag_remove("found", "1.0", tk.END)
            self.text_area.tag_add("found", index, end_index)
            self.text_area.tag_config("found", background="yellow")
            self.text_area.mark_set(tk.INSERT, end_index)
            self.text_area.see(index)
        else:
            if messagebox.askyesno("Search", "Reached end. Continue from beginning?"):
                self.text_area.mark_set(tk.INSERT, "1.0")
                self.find_next()

            current_pos = self.text_area.index(tk.INSERT)
            index = self.text_area.search(search_term, current_pos, tk.END)

            if index:
                end_index = f"{index}+{len(search_term)}c"
                self.text_area.tag_add("found", index, end_index)
                self.text_area.tag_config("found", background="yellow")
                self.text_area.mark_set(tk.INSERT, end_index)
                self.text_area.see(index)
            else:
                restart_search = messagebox.askyesno("Search", "Reached the end of the document. Continue from the beginning?")
                if restart_search:
                    self.text_area.mark_set(tk.INSERT, "1.0")
                    self.find_next()

    def select_all(self):
        self.text_area.tag_add("sel", "1.0", "end")

    def toggle_word_wrap(self):
        wrap_mode = tk.WORD if self.word_wrap.get() else tk.NONE
        self.text_area.config(wrap=wrap_mode)

    def toggle_toolbar(self):
        if self.show_toolbar.get():
            self.toolbar_frame.pack(side=tk.TOP, fill=tk.X, before=self.text_area_frame)
        else:
            self.toolbar_frame.pack_forget()

    def toggle_statusbar(self):
        if self.show_statusbar.get():
            self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        else:
            self.status_bar.pack_forget()

    def open_help(self):
        help_file_path = "docs\\help.rtf"
        if os.path.exists(help_file_path):
            try:
                os.startfile(help_file_path)
            except Exception as e:
                messagebox.showerror("Error", f"Could not open help file:\n{e}")
        else:
            messagebox.showerror("Error", "Help file not found.")

    def show_about_wrapper(self, event=None):
        if event and event.state & 0x4:
            self.show_alternative_about()
        else:
            self.show_about()

    def show_alternative_about(self, event=None):
        about_window = tk.Toplevel(self.root)
        about_window.title("Alternative About")
        about_window.geometry("400x300")
        about_window.resizable(False, False)

        try:
            about_icon = PhotoImage(file="icons/flower.png")
        except Exception as e:
            print(f"Error loading image: {e}")
            about_icon = None

        if about_icon:
            image_label = tk.Label(about_window, image=about_icon)
            image_label.image = about_icon
            image_label.pack(pady=10)

        title_label = tk.Label(
            about_window,
            text="SimpleView (Secret Mode)",
        )
        title_label.pack(pady=5)

        description_label = tk.Label(
            about_window,
            text=(
                "(c) WinXP655 2025\n\n"
                "This is a secret version of the About window.\n"
                "You found it by pressing Ctrl+Alt+H! This is just a simple easter egg.\n\n"
                "Check out the project here: https://github.com/WinXP655/SimpleEdit"
            ),
            wraplength=350,
            justify="center"
        )
        description_label.pack(pady=10)

        close_button = tk.Button(about_window, text="Close", command=about_window.destroy)
        close_button.pack(pady=10)

    def show_about(self):
        about_window = tk.Toplevel(self.root)
        about_window.title("About")
    
        about_window.geometry("350x250")
    
        about_window.resizable(False, False)

        try:
            about_icon = PhotoImage(file="icons/sv.png")
        except Exception as e:
            print(f"Error loading image: {e}")
            about_icon = None

        if about_icon:
            image_label = tk.Label(about_window, image=about_icon)
            image_label.image = about_icon
            image_label.pack(pady=10)

        title_label = tk.Label(about_window, text="SimpleView", font=("Microsoft Sans Serif", 18))
        title_label.pack(pady=5)

        description_label = tk.Label(about_window, text="(c) WinXP655 2025\n\nA simple text viewer made with Python. Read-only mode", wraplength=250, justify="center")
        description_label.pack(pady=10)

        close_button = tk.Button(about_window, text="Close", command=about_window.destroy)
        close_button.pack(pady=10)

        window_width = 350
        window_height = 250
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()

        position_top = int(screen_height / 2 - window_height / 2)
        position_right = int(screen_width / 2 - window_width / 2)

        about_window.geometry(f'{window_width}x{window_height}+{position_right}+{position_top}')

if __name__ == "__main__":
    root = tk.Tk()
    app = NotepadApp(root)
    root.mainloop()