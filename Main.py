
import tkinter as tk
from tkinter import messagebox
from pynput.keyboard import Controller, Listener

CRIMSON = "#A50019"
BLACK = "#080808"
WHITE = "#FFFFFF"
GRAY = "#888888"

# Temporary testing key. Real purchase validation comes later.
TEST_LICENSE = "FORTEDIT-TEST-2026"

keyboard = Controller()


class FortEdit:
    def __init__(self, root):
        self.root = root
        self.root.title("FORTEDIT ULTIMATE")
        self.root.geometry("480x580")
        self.root.configure(bg=BLACK)
        self.root.resizable(False, False)

        self.edit_key = "e"
        self.output_key = "p"
        self.macro_enabled = False
        self.output_held = False
        self.listener = None

        self.show_login()
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def clear(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def heading(self):
        tk.Label(
            self.root, text="FORTEDIT",
            font=("Arial", 32, "bold"),
            fg=CRIMSON, bg=BLACK
        ).pack(pady=(35, 0))

        tk.Label(
            self.root, text="ULTIMATE",
            font=("Arial", 15, "bold"),
            fg=WHITE, bg=BLACK
        ).pack(pady=(0, 30))

    def make_button(self, parent, text, command):
        return tk.Button(
            parent, text=text, command=command,
            bg=CRIMSON, fg=WHITE,
            activebackground="#D00024",
            activeforeground=WHITE,
            font=("Arial", 12, "bold"),
            relief="flat", cursor="hand2", pady=13
        )

    def show_login(self):
        self.clear()
        self.heading()

        tk.Label(
            self.root, text="PLEASE ENTER LICENSE KEY",
            font=("Arial", 15, "bold"),
            fg=WHITE, bg=BLACK
        ).pack(pady=20)

        self.license_entry = tk.Entry(
            self.root, font=("Arial", 13),
            justify="center", bg="#181818",
            fg=WHITE, insertbackground=WHITE,
            relief="flat"
        )
        self.license_entry.pack(
            padx=55, fill="x", ipady=14
        )

        self.make_button(
            self.root, "ACTIVATE", self.activate
        ).pack(padx=55, fill="x", pady=25)

        tk.Label(
            self.root, text="FORTEDIT © ALL RIGHTS RESERVED",
            fg=GRAY, bg=BLACK,
            font=("Arial", 9)
        ).pack(side="bottom", pady=25)

    def activate(self):
        key = self.license_entry.get().strip()

        if key == TEST_LICENSE:
            self.show_dashboard()
        else:
            messagebox.showerror(
                "Activation Failed", "INVALID LICENSE KEY"
            )

    def show_dashboard(self):
        self.clear()
        self.heading()

        tk.Label(
            self.root, text="ULTIMATE CONTROL PANEL",
            font=("Arial", 15, "bold"),
            fg=WHITE, bg=BLACK
        ).pack(pady=10)

        tk.Label(
            self.root, text="EDIT KEY",
            fg=WHITE, bg=BLACK,
            font=("Arial", 11, "bold")
        ).pack(pady=(15, 5))

        self.edit_entry = tk.Entry(
            self.root, font=("Arial", 14),
            justify="center", bg="#181818",
            fg=WHITE, insertbackground=WHITE
        )
        self.edit_entry.insert(0, "E")
        self.edit_entry.pack(
            ipady=8, padx=100, fill="x"
        )

        tk.Label(
            self.root, text="OUTPUT / DRAG KEY",
            fg=WHITE, bg=BLACK,
            font=("Arial", 11, "bold")
        ).pack(pady=(18, 5))

        self.output_entry = tk.Entry(
            self.root, font=("Arial", 14),
            justify="center", bg="#181818",
            fg=WHITE, insertbackground=WHITE
        )
        self.output_entry.insert(0, "P")
        self.output_entry.pack(
            ipady=8, padx=100, fill="x"
        )

        self.status = tk.Label(
            self.root, text="MACRO STOPPED",
            fg=CRIMSON, bg=BLACK,
            font=("Arial", 12, "bold")
        )
        self.status.pack(pady=20)

        self.toggle_button = self.make_button(
            self.root, "START MACRO", self.toggle_macro
        )
        self.toggle_button.pack(
            padx=70, fill="x", pady=5
        )

        self.make_button(
            self.root, "LOG OUT", self.logout
        ).pack(padx=70, fill="x", pady=10)

    def toggle_macro(self):
        if self.macro_enabled:
            self.stop_macro()
            return

        edit = self.edit_entry.get().strip().lower()
        output = self.output_entry.get().strip().lower()

        if len(edit) != 1 or len(output) != 1:
            messagebox.showerror(
                "Invalid Keys",
                "Enter one character for each key."
            )
            return

        if edit == output:
            messagebox.showerror(
                "Invalid Keys",
                "The two keys must be different."
            )
            return

        self.edit_key = edit
        self.output_key = output

        try:
            self.listener = Listener(
                on_press=self.on_press,
                on_release=self.on_release
            )
            self.listener.start()
        except Exception as error:
            self.listener = None
            messagebox.showerror("Keyboard Error", str(error))
            return

        self.macro_enabled = True
        self.status.config(text="MACRO RUNNING", fg="#00CC66")
        self.toggle_button.config(text="STOP MACRO")

    def on_press(self, key):
        try:
            pressed = key.char.lower() if key.char else None
        except AttributeError:
            pressed = None

        if (
            self.macro_enabled
            and pressed == self.edit_key
            and not self.output_held
        ):
            keyboard.press(self.output_key)
            self.output_held = True

    def on_release(self, key):
        try:
            released = key.char.lower() if key.char else None
        except AttributeError:
            released = None

        if released == self.edit_key and self.output_held:
            keyboard.release(self.output_key)
            self.output_held = False

    def stop_macro(self):
        self.macro_enabled = False

        if self.output_held:
            keyboard.release(self.output_key)
            self.output_held = False

        if self.listener:
            self.listener.stop()
            self.listener = None

        if hasattr(self, "status"):
            self.status.config(text="MACRO STOPPED", fg=CRIMSON)

        if hasattr(self, "toggle_button"):
            self.toggle_button.config(text="START MACRO")

    def logout(self):
        self.stop_macro()
        self.show_login()

    def close(self):
        self.stop_macro()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = FortEdit(root)
    root.mainloop()

