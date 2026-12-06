import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
from datetime import datetime
import os
import tkinter.font as tkFont
from tkinter import PhotoImage
import tkinter.font as tkFont
import ctypes
import sys

class NotepadApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SimpleEdit")
        self.file_path = file_path
        self.word_wrap = False
        self.is_modified = False
        self.last_search_term = ""

        self.show_toolbar = tk.BooleanVar(value=True)
        self.show_statusbar = tk.BooleanVar(value=True)
        self.word_wrap = tk.BooleanVar(value=False)

        self.default_font = tkFont.nametofont("TkDefaultFont")
        self.default_font.config(family="Microsoft Sans Serif", size=8)

        self.toolbar_frame = tk.Frame(self.root)
        self.toolbar_frame.pack(side=tk.TOP, fill=tk.X)

        self.create_toolbar()

        self.text_area_frame = tk.Frame(self.root)
        self.text_area_frame.pack(expand=True, fill='both')

        self.text_area = tk.Text(self.text_area_frame, wrap=tk.NONE, undo=True, font=("Courier New", 11))
        self.scrollbar = tk.Scrollbar(self.text_area_frame, command=self.text_area.yview)
        self.text_area.config(yscrollcommand=self.scrollbar.set)

        self.text_area.pack(expand=True, fill='both', side=tk.LEFT)
        self.scrollbar.pack(side=tk.RIGHT, fill='y')

        self.status_bar = tk.Label(self.root, text="New", bd=1, relief=tk.SUNKEN, anchor=tk.W, font=self.default_font, height=1)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X, pady=2)
        
        self.root.minsize(width=400, height=250)

        self.menu = tk.Menu(self.root, font=self.default_font)
        self.root.config(menu=self.menu)

        self.toggle_toolbar()
        self.toggle_statusbar()

        self.icons = self.load_icons()

        self.file_menu = tk.Menu(self.menu, tearoff=0)
        self.menu.add_cascade(label="File", menu=self.file_menu)
        self.add_menu_command(self.file_menu, "New", "new", self.new_file, accelerator="Ctrl+N")
        self.add_menu_command(self.file_menu, "Open...", "open", self.open_file, accelerator="Ctrl+O")
        self.add_menu_command(self.file_menu, "Save", "save", self.save_file, accelerator="Ctrl+S")
        self.add_menu_command(self.file_menu, "Save As...", "save_as", self.save_as, accelerator="Ctrl+Shift+S")
        self.file_menu.add_separator()
        self.add_menu_command(self.file_menu, "Print", "printfile", self.print_file, accelerator="Ctrl+P")
        self.add_menu_command(self.file_menu, "Print Preview", "printprev", self.print_preview, accelerator="Ctrl+Shift+P")
        self.file_menu.add_separator()
        self.add_menu_command(self.file_menu, "Exit", "exit", self.exit_app, accelerator="Alt+F4")

        self.edit_menu = tk.Menu(self.menu, tearoff=0)
        self.menu.add_cascade(label="Edit", menu=self.edit_menu)
        self.add_menu_command(self.edit_menu, "Undo", "undo", self.undo, accelerator="Ctrl+Z")
        self.add_menu_command(self.edit_menu, "Redo", "redo", self.redo, accelerator="Ctrl+Y")
        self.edit_menu.add_separator()
        self.add_menu_command(self.edit_menu, "Cut", "cut", self.cut, accelerator="Ctrl+X")
        self.add_menu_command(self.edit_menu, "Copy", "copy", self.copy, accelerator="Ctrl+C")
        self.add_menu_command(self.edit_menu, "Paste", "paste", self.paste, accelerator="Ctrl+V")
        self.add_menu_command(self.edit_menu, "Delete", "delete", self.delete, accelerator="Del")
        self.edit_menu.add_separator()
        self.add_menu_command(self.edit_menu, "Select All", "select_all", self.select_all, accelerator="Ctrl+A")
        self.add_menu_command(self.edit_menu, "Insert Time and Date", "date_time", self.insert_time_date, accelerator="F5")

        self.view_menu = tk.Menu(self.menu, tearoff=0)
        self.add_menu_command(self.view_menu, "Decrease Font", "decrease", self.decrease_font_size, accelerator="Ctrl+Up")
        self.add_menu_command(self.view_menu, "Increase Font", "increase", self.increase_font_size, accelerator="Ctrl+Down")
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
        self.search_menu.add_separator()
        self.add_menu_command(self.search_menu, "Replace", "replace", self.replace, accelerator="Ctrl+H")

        self.help_menu = tk.Menu(self.menu, tearoff=0)
        self.menu.add_cascade(label="Help", menu=self.help_menu)
        self.add_menu_command(self.help_menu, "License", "license", self.open_license, accelerator="Alt+L")
        self.help_menu.add_separator()
        self.add_menu_command(self.help_menu, "Help", "help", self.open_help, accelerator="F1")
        self.add_menu_command(self.help_menu, "About", "about", self.show_about_wrapper, accelerator="Ctrl+F1")

        """Создает контекстное меню."""
        self.context_menu = tk.Menu(self.root, tearoff=0)

        self.add_menu_command(self.context_menu, "Undo", "undo", self.undo)
        self.context_menu.add_separator()
        self.add_menu_command(self.context_menu, "Cut", "cut", self.cut)
        self.add_menu_command(self.context_menu, "Copy", "copy", self.copy)
        self.add_menu_command(self.context_menu, "Paste", "paste", self.paste)
        self.add_menu_command(self.context_menu, "Delete", "delete", self.delete)
        self.context_menu.add_separator()
        self.add_menu_command(self.context_menu, "Select All", "select_all", self.select_all)

        self.bind_shortcuts()

        self.text_area.bind("<Button-3>", self.show_context_menu)
        self.text_area.bind("<Key>", self.mark_as_modified)

        if self.file_path:
            self.open_file_from_arg()

    def open_file_from_arg(self):
        try:
            with open(self.file_path, 'r', encoding='utf-8') as file:
                content = file.read()
                self.text_area.config(state=tk.NORMAL)
                self.text_area.delete(1.0, tk.END)
                self.text_area.insert(tk.END, content)
                self.is_modified = False
                self.update_status_bar()
        except Exception as e:
            messagebox.showerror("Error", f"Could not open file: {e}")

    def load_icons(self):
        icons = {
            "new": "icons/new.png",
            "open": "icons/open.png",
            "save": "icons/save.png",
            "save_as": "icons/save_as.png",
            "exit": "icons/exit.png",
            "undo": "icons/undo.png",
            "redo": "icons/redo.png",
            "cut": "icons/cut.png",
            "copy": "icons/copy.png",
            "paste": "icons/paste.png",
            "help": "icons/help.png",
            "delete": "icons/delete.png",
            "find": "icons/find.png",
            "find_next": "icons/find_next.png",
            "replace": "icons/replace.png",
            "about": "icons/about.png",
            "word_wrap": "icons/word_wrap.png",
            "select_all": "icons/select_all.png",
            "date_time": "icons/date_time.png",
            "toolbar": "icons/toolbar.png",
            "statusbar": "icons/statusbar.png",
            "printfile": "icons/print.png",
            "printprev": "icons/print_prev.png",
            "license": "icons/license.png",
            "decrease": "icons/decrease_font.png",
            "increase": "icons/increase_font.png"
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
            "new": "icons/new.png",
            "open": "icons/open.png",
            "save": "icons/save.png",
            "save_as": "icons/save_as.png",
            "cut": "icons/cut.png",
            "copy": "icons/copy.png",
            "paste": "icons/paste.png",
            "about": "icons/about.png",
            "exit": "icons/exit.png",
            "undo": "icons/undo.png",
            "redo": "icons/redo.png",
            "help": "icons/help.png",
            "delete": "icons/delete.png",
            "find": "icons/find.png",
            "find_next": "icons/find_next.png",
            "replace": "icons/replace.png",
            "word_wrap": "icons/word_wrap.png",
            "select_all": "icons/select_all.png",
            "date_time": "icons/date_time.png",
            "toolbar": "icons/toolbar.png",
            "statusbar": "icons/statusbar.png",
            "print": "icons/print.png",
            "print_prev": "icons/print_prev.png",
            "license": "icons/license.png",
            "decrease": "icons/decrease_font.png",
            "increase": "icons/increase_font.png"
        }

        loaded_icons = {}
        for name, path in icons.items():
            try:
                loaded_icons[name] = tk.PhotoImage(file=path)
            except Exception as e:
                print(f"Error loading icon: {path} - {e}")
                loaded_icons[name] = None

        column_index = 0

        new_button = tk.Button(self.toolbar_frame, image=loaded_icons["new"], command=self.new_file)
        new_button.grid(row=0, column=column_index, padx=2, pady=2)
        new_button.image = loaded_icons["new"]
        column_index += 1

        open_button = tk.Button(self.toolbar_frame, image=loaded_icons["open"], command=self.open_file)
        open_button.grid(row=0, column=column_index, padx=2, pady=2)
        open_button.image = loaded_icons["open"]
        column_index += 1

        save_button = tk.Button(self.toolbar_frame, image=loaded_icons["save"], command=self.save_file)
        save_button.grid(row=0, column=column_index, padx=2, pady=2)
        save_button.image = loaded_icons["save"]
        column_index += 1

        save_as_button = tk.Button(self.toolbar_frame, image=loaded_icons["save_as"], command=self.save_as)
        save_as_button.grid(row=0, column=column_index, padx=2, pady=2)
        save_as_button.image = loaded_icons["save_as"]
        column_index += 1

        separator1 = tk.Frame(self.toolbar_frame, width=2, bg="gray")
        separator1.grid(row=0, column=column_index, padx=5, pady=2, sticky="ns")
        column_index += 1

        print_button = tk.Button(self.toolbar_frame, image=loaded_icons["print"], command=self.print_file)
        print_button.grid(row=0, column=column_index, padx=2, pady=2)
        print_button.image = loaded_icons["print"]
        column_index += 1

        print_prev_button = tk.Button(self.toolbar_frame, image=loaded_icons["print_prev"], command=self.print_preview)
        print_prev_button.grid(row=0, column=column_index, padx=2, pady=2)
        print_prev_button.image = loaded_icons["print_prev"]
        column_index += 1

        separator2 = tk.Frame(self.toolbar_frame, width=2, bg="gray")
        separator2.grid(row=0, column=column_index, padx=5, pady=2, sticky="ns")
        column_index += 1

        cut_button = tk.Button(self.toolbar_frame, image=loaded_icons["cut"], command=self.cut)
        cut_button.grid(row=0, column=column_index, padx=2, pady=2)
        cut_button.image = loaded_icons["cut"]
        column_index += 1

        copy_button = tk.Button(self.toolbar_frame, image=loaded_icons["copy"], command=self.copy)
        copy_button.grid(row=0, column=column_index, padx=2, pady=2)
        copy_button.image = loaded_icons["copy"]
        column_index += 1

        paste_button = tk.Button(self.toolbar_frame, image=loaded_icons["paste"], command=self.paste)
        paste_button.grid(row=0, column=column_index, padx=2, pady=2)
        paste_button.image = loaded_icons["paste"]
        column_index += 1

        separator3 = tk.Frame(self.toolbar_frame, width=2, bg="gray")
        separator3.grid(row=0, column=column_index, padx=5, pady=2, sticky="ns")
        column_index += 1

        find_button = tk.Button(self.toolbar_frame, image=loaded_icons["find"], command=self.find)
        find_button.grid(row=0, column=column_index, padx=2, pady=2)
        find_button.image = loaded_icons["find"]
        column_index += 1

        replace_button = tk.Button(self.toolbar_frame, image=loaded_icons["replace"], command=self.replace)
        replace_button.grid(row=0, column=column_index, padx=2, pady=2)
        replace_button.image = loaded_icons["replace"]
        column_index += 1

        separator4 = tk.Frame(self.toolbar_frame, width=2, bg="gray")
        separator4.grid(row=0, column=column_index, padx=5, pady=2, sticky="ns")
        column_index += 1

        about_button = tk.Button(self.toolbar_frame, image=loaded_icons["about"], command=self.show_about)
        about_button.grid(row=0, column=column_index, padx=2, pady=2)
        about_button.image = loaded_icons["about"]
        column_index += 1

        exit_button = tk.Button(self.toolbar_frame, image=loaded_icons["exit"], command=self.exit_app)
        exit_button.grid(row=0, column=column_index, padx=2, pady=2)
        exit_button.image = loaded_icons["exit"]

        self.toolbar_frame.pack(side=tk.TOP, fill=tk.X)

    def bind_shortcuts(self):
        self.root.bind("<Control-n>", lambda event: self.new_file())
        self.root.bind("<Control-o>", lambda event: self.open_file())
        self.root.bind("<Control-s>", lambda event: self.save_file())
        self.root.bind("<Control-S>", lambda event: self.save_as())
        self.root.bind("<Control-p>", lambda event: self.print_file())
        self.root.bind("<Control-P>", lambda event: self.print_file())
        self.root.bind("<Alt-F4>", lambda event: self.exit_app())

        self.root.bind("<Control-z>", lambda event: self.undo())
        self.root.bind("<Control-y>", lambda event: self.redo())
        self.root.bind("<Control-x>", lambda event: self.cut())
        self.root.bind("<Control-c>", lambda event: self.copy())
        self.root.bind("<Control-v>", lambda event: self.paste())
        self.root.bind("<Delete>", lambda event: self.delete())
        self.root.bind("<Control-a>", lambda event: self.select_all())
        self.root.bind("<F5>", lambda event: self.insert_time_date())

        self.root.bind("<Control-Up>", lambda event: self.increase_font_size())
        self.root.bind("<Control-Down>", lambda event: self.decrease_font_size())
        self.root.bind("<Alt-t>", lambda event: self.toggle_toolbar())
        self.root.bind("<Alt-s>", lambda event: self.toggle_statusbar())
        self.root.bind("<Alt-w>", lambda event: self.toggle_word_wrap())

        self.root.bind("<Control-f>", lambda event: self.find())
        self.root.bind("<F3>", lambda event: self.find_next())
        self.root.bind("<Control-h>", lambda event: self.replace())

        self.root.bind("<Alt-l>", lambda event: self.open_license())
        self.root.bind("<F1>", lambda event: self.open_help())
        self.root.bind("<Control-F1>", lambda event: self.show_about_wrapper())

        self.root.bind("<Control-Alt-h>", lambda event: self.show_alternative_about())

    def check_unsaved_changes(self):
        if self.is_modified:
            response = messagebox.askyesnocancel(
                "Unsaved changes",
                "You have unsaved changes. Do you want to save them?",
                icon=messagebox.WARNING
            )
            if response is None:
                return False
            elif response:
                if not self.save_file():
                    return False
        return True

    def new_file(self):
        if not self.check_unsaved_changes():
            return
        self.text_area.delete(1.0, tk.END)
        self.file_path = None
        self.is_modified = False
        self.update_status_bar()

    def open_file(self):
        if not self.check_unsaved_changes():
            return
        file_path = filedialog.askopenfilename(defaultextension=".txt", filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")])
        if file_path:
            self.file_path = file_path
            try:
                with open(file_path, 'r', encoding='utf-8') as file:
                    content = file.read()
                    self.text_area.config(state=tk.NORMAL)
                    self.text_area.delete(1.0, tk.END)
                    self.text_area.insert(tk.END, content)
                self.is_modified = False
                self.update_status_bar()
            except Exception as e:
                messagebox.showerror("Error", f"Could not open file:\n{e}")

    def mark_as_modified(self, event=None):
        """Отмечает файл как изменённый."""
        self.is_modified = True
        self.update_status_bar()

    def update_status_bar(self):
        if self.file_path:
            file_size = os.path.getsize(self.file_path)
            status_text = f"{self.file_path}{'*' if self.is_modified else ''} ({file_size} bytes)"
        else:
            status_text = "New" + ('*' if self.is_modified else '')
        self.status_bar.config(text=status_text)

    def save_file(self):
        if self.file_path:
            try:
                with open(self.file_path, 'w', encoding='utf-8') as file:
                    file.write(self.text_area.get(1.0, tk.END))
                self.is_modified = False
                self.update_status_bar()
            except Exception as e:
                messagebox.showerror("Error", f"Could not save file:\n{e}")
            return False
        else:
            return self.save_as()

    def save_as(self):
        file_path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")])
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as file:
                    file.write(self.text_area.get(1.0, tk.END))
                self.file_path = file_path
                self.is_modified = False
                self.update_status_bar()
            except Exception as e:
                messagebox.showerror("Error", f"Could not save file:\n{e}")

    def exit_app(self):
        if not self.check_unsaved_changes():
            return
        self.root.quit()

    def undo(self):
        self.text_area.event_generate("<<Undo>>")

    def redo(self):
        self.text_area.event_generate("<<Redo>>")

    def cut(self):
        self.text_area.event_generate("<<Cut>>")

    def copy(self):
        self.text_area.event_generate("<<Copy>>")

    def paste(self):
        self.text_area.event_generate("<<Paste>>")

    def delete(self):
        try:
            if self.text_area.tag_ranges("sel"):
                self.text_area.delete("sel.first", "sel.last")
        except Exception as e:
            print(f"Error deleting text: {e}")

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

    def replace(self):
        def do_replace():
            find_text = find_entry.get()
            replace_text = replace_entry.get()

            pos = "1.0"
            
            while True:
                pos = self.text_area.search(find_text, pos, stopindex=tk.END)
                if not pos:
                    break
                end_pos = f"{pos}+{len(find_text)}c"
                self.text_area.delete(pos, end_pos)
                self.text_area.insert(pos, replace_text)
                pos = end_pos

        replace_window = tk.Toplevel(self.root)
        replace_window.title("Replace Text")
        
        find_label = tk.Label(replace_window, text="Find:")
        find_label.grid(row=0, column=0, padx=5, pady=5)

        find_entry = tk.Entry(replace_window)
        find_entry.grid(row=0, column=1, padx=5, pady=5)

        replace_label = tk.Label(replace_window, text="Replace with:")
        replace_label.grid(row=1, column=0, padx=5, pady=5)

        replace_entry = tk.Entry(replace_window)
        replace_entry.grid(row=1, column=1, padx=5, pady=5)

        replace_button = tk.Button(replace_window, text="Replace", command=do_replace)
        replace_button.grid(row=2, column=0, columnspan=2, pady=5)

        close_button = tk.Button(replace_window, text="Close", command=replace_window.destroy)
        close_button.grid(row=3, column=0, columnspan=2, pady=5)


    def select_all(self):
        self.text_area.tag_add("sel", "1.0", "end")

    def insert_time_date(self):
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.text_area.insert(tk.INSERT, current_time)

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

    def print_file(self):
        messagebox.showinfo("Print", "Printing is not implemented yet.")

    def print_preview(self):
        messagebox.showinfo("Print Preview", "Print Preview is not implemented yet.")

    # V2hhdCBhcmUgeW91IHRyeWluZyB0byBmaW5kIGhlcmUgYnJvPw==

    def open_license(self):
        license_file_path = os.path.join("docs", "license.txt")

        if os.path.exists(license_file_path):
            try:
                os.startfile(license_file_path)
            except Exception as e:
                messagebox.showerror("Error", f"Could not open license file:\n{e}")
        else:
            messagebox.showerror("Error", "License file not found. Please make sure 'docs\\license.txt' exists.")

    def increase_font_size(self):
        MIN_FONT_SIZE = 6
        MAX_FONT_SIZE = 72
        current_font = tkFont.nametofont("TkDefaultFont")
        current_size = current_font.cget("size")
        if current_size < MAX_FONT_SIZE:
            current_font.configure(size=current_size + 2)

        text_font = tkFont.Font(font=self.text_area.cget("font"))
        text_size = text_font.cget("size")
        if text_size < MAX_FONT_SIZE:
            self.text_area.configure(font=(text_font.cget("family"), text_size + 2))

    def decrease_font_size(self):
        MIN_FONT_SIZE = 6
        MAX_FONT_SIZE = 72
        current_font = tkFont.nametofont("TkDefaultFont")
        current_size = current_font.cget("size")
        if current_size > MIN_FONT_SIZE:
            current_font.configure(size=current_size - 2)

        text_font = tkFont.Font(font=self.text_area.cget("font"))
        text_size = text_font.cget("size")
        if text_size > MIN_FONT_SIZE:
            self.text_area.configure(font=(text_font.cget("family"), text_size - 2))

    def open_help(self):
        help_file_path = r"docs\help.rtf"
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
            text="SimpleEdit (Secret Mode)",
            font=("Microsoft Sans Serif", 16)
        )
        title_label.pack(pady=5)

        description_label = tk.Label(
            about_window,
            text=(
                "(c) WinXP655 2025\n\n"
                "This is an alternative version of the About window.\n"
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
            about_icon = PhotoImage(file="icons/se.png")
        except Exception as e:
            print(f"Error loading image: {e}")
            about_icon = None

        if about_icon:
            image_label = tk.Label(about_window, image=about_icon)
            image_label.image = about_icon
            image_label.pack(pady=10)

        title_label = tk.Label(about_window, text="SimpleEdit", font=("Microsoft Sans Serif", 16))
        title_label.pack(pady=5)

        description_label = tk.Label(about_window, text="(c) WinXP655 2025\n\nA simple text editor made with Python. Inspired by a Windows Notepad from Windows 95", wraplength=250, justify="center")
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
    
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
    else:
        file_path = None
    
    app = NotepadApp(root)
    root.mainloop()