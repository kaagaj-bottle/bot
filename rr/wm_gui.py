import logging
import time
import tkinter as tk
import tkinter.font as tkFont
from dataclasses import dataclass
from functools import partial
from queue import Empty, Queue
from threading import Thread
from tkinter.font import nametofont
from tkinter.scrolledtext import ScrolledText
from typing import Any, Callable, Literal, Optional, Tuple, cast

from rr.window.exceptions import WindowNotFoundError
from rr.window_manager_utils import (
    focus_browser_bot,
    focus_window,
    get_browser_bot_title_pair,
    stack_browsers,
)

LogColors = Literal["INFO", "DEBUG", "WARNING", "ERROR", "CRITICAL"]


def read_only_text_callback(event: Any):
    """
    This callback can be used by Entry for <Key> event
    to make the widget read-only but still selectable
    and ctrl+c and ctrl+a works
    """
    if event.state == 12 and event.keysym in ["a", "c"]:
        return
    else:
        return "break"


class Ticket:
    """
    Ticket is a thread-safe way to update GUI from other threads.
    For example; logging to conosle or updating an entry value.
    """


class Event:
    """
    Event is a thread-safe way to send GUI changes to other threads.
    For example; when a checkbox is checked in GUI.
    """


@dataclass
class LogTicket(Ticket):
    value: str
    color: LogColors


class TkinterHandler(logging.Handler):
    def __init__(self, queue: Queue[Ticket]):
        super().__init__()
        self.queue = queue

    def emit(self, record: logging.LogRecord):
        """Writes the message"""
        msg = self.format(record) + "\n"
        level = cast(LogColors, record.levelname)
        self.queue.put(LogTicket(msg, level))


class WorkersListFrame(tk.LabelFrame):
    def __init__(
        self,
        browser_bot_title_pairs: list[tuple[str, str]],
        tickets: Queue[Ticket] = Queue(),
        on_reset_btn_click: Optional[Callable[[], None]] = None,
    ):
        super().__init__(text="Workers", padx=2, pady=2)
        self.tickets = tickets
        self.browser_bot_title_pairs = browser_bot_title_pairs
        self.on_reset = on_reset_btn_click

        # Create Listbox with scrollbar
        self.listbox = tk.Listbox(self, height=10, selectmode=tk.SINGLE)
        self.scrollbar = tk.Scrollbar(
            self,
            orient=tk.VERTICAL,
            command=cast(Callable[..., None], self.listbox.yview),
        )
        self.listbox.configure(yscrollcommand=self.scrollbar.set)

        # Add worker titles to listbox
        for _, bot_title in browser_bot_title_pairs:
            self.listbox.insert(tk.END, bot_title)

        # Pack widgets
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Bind click event for mouse interaction
        self.listbox.bind("<<ListboxSelect>>", self.on_select)

        # Prevent listbox from handling Tab key
        self.listbox.bind("<Tab>", lambda e: "break")
        self.listbox.bind("<Shift-Tab>", lambda e: "break")

        # Set initial selection
        if browser_bot_title_pairs:
            self.listbox.selection_set(0)
            self.listbox.see(0)

    def disable(self):
        self.listbox.config(state="disabled")

    def enable(self):
        self.listbox.config(state="normal")

    def on_click(self, browser_bot_title_pair: tuple[str, str]):
        try:
            focus_browser_bot(browser_bot_title_pair[0], browser_bot_title_pair[1])
        except WindowNotFoundError:
            self.tickets.put(
                LogTicket("Window not found. Resetting lists...\n", "ERROR")
            )
            if self.on_reset:
                self.on_reset()

    def on_select(self, event: Any) -> None:
        selection: Tuple[int, ...] = self.listbox.curselection()
        if selection:
            index = selection[0]
            if index < len(self.browser_bot_title_pairs):
                self.on_click(self.browser_bot_title_pairs[index])

    def get_current_selection(self) -> int:
        selection: Tuple[int, ...] = self.listbox.curselection()
        return selection[0] if selection else 0

    def set_selection(self, index: int):
        if 0 <= index < len(self.browser_bot_title_pairs):
            self.listbox.selection_clear(0, tk.END)
            self.listbox.selection_set(index)
            self.listbox.see(index)
            self.listbox.activate(index)


class ResetButtonFrame(tk.LabelFrame):
    def __init__(self, command: Callable[[], None]):
        super().__init__(text="", padx=2, pady=2)
        self.button = tk.Button(
            self,
            text="Reset",
            font=tkFont.Font(weight="bold", size=8),
            command=command,
            relief="raised",
        )
        self.columnconfigure(0, weight=1)
        self.button.grid(row=0, sticky="NSEW")
        self.is_focused = False

    def disable(self):
        self.button.config(state="disabled")

    def enable(self):
        self.button.config(state="normal")

    def highlight(self):
        self.button.config(relief="sunken", bg="lightblue")
        self.is_focused = True

    def unhighlight(self):
        self.button.config(relief="raised", bg="SystemButtonFace")
        self.is_focused = False


class HideBrowserButtonFrame(tk.LabelFrame):
    def __init__(self, command: Callable[[], None]):
        super().__init__(text="", padx=2, pady=2)
        self.button = tk.Button(
            self,
            text="Hide Browser",
            font=tkFont.Font(weight="bold", size=8),
            command=command,
            relief="raised",
        )
        self.columnconfigure(0, weight=1)
        self.button.grid(row=0, sticky="NSEW")
        self.is_focused = False

    def disable(self):
        self.button.config(state="disabled")

    def enable(self):
        self.button.config(state="normal")

    def highlight(self):
        self.button.config(relief="sunken", bg="lightblue")
        self.is_focused = True

    def unhighlight(self):
        self.button.config(relief="raised", bg="SystemButtonFace")
        self.is_focused = False


class StackBrowsersButtonFrame(tk.LabelFrame):
    def __init__(self, command: Callable[[], None]):
        super().__init__(text="", padx=2, pady=2)
        self.button = tk.Button(
            self,
            text="Stack Browsers",
            font=tkFont.Font(weight="bold", size=8),
            command=command,
            relief="raised",
        )
        self.columnconfigure(0, weight=1)
        self.button.grid(row=0, sticky="NSEW")
        self.is_focused = False

    def disable(self):
        self.button.config(state="disabled")

    def enable(self):
        self.button.config(state="normal")

    def highlight(self):
        self.button.config(relief="sunken", bg="lightblue")
        self.is_focused = True

    def unhighlight(self):
        self.button.config(relief="raised", bg="SystemButtonFace")
        self.is_focused = False


class ConsoleFrame(tk.LabelFrame):
    def __init__(self):
        super().__init__(text="Console", padx=2, pady=2)
        self.length = 0
        self.text = ScrolledText(self, height=0)
        self.text.bind("<Key>", read_only_text_callback)
        tag_config = partial(
            self.text.tag_config,
            selectforeground="white",
            selectbackground="#0078D7",
        )
        tag_config("INFO", foreground="cyan4")
        tag_config("DEBUG", foreground="grey")
        tag_config("WARNING", foreground="orange")
        tag_config("ERROR", foreground="red")
        tag_config("CRITICAL", foreground="red", underline=True)
        self.text.pack(fill="both", expand=True)


class GUI(tk.Tk):
    def __init__(
        self,
    ):
        super().__init__()

        # GUI configuration
        self.title("Window Manager")
        self.default_font = nametofont("TkDefaultFont")
        self.default_font.configure(size=8)
        self.option_add("*Font", self.default_font)  # type: ignore
        self.geometry("276x600+0+0")

        # Make window always on top
        self.attributes("-topmost", True)

        self.browser_bot_title_pairs: list[tuple[str, str]] = []

        # Thread safe data types
        self.tickets: Queue[Ticket] = Queue()
        self.event_queues: list[Queue[Event]] = []

        # Keyboard navigation state
        self.current_section = "buttons"
        self.setup_global_keyboard_navigation()

        # GUI contents
        self.workers_frame = WorkersListFrame(
            self.browser_bot_title_pairs, self.tickets, self.on_reset_btn_click
        )
        self.workers_frame.pack(fill="both")

        self.reset_button = ResetButtonFrame(command=self.on_reset_btn_click)
        self.reset_button.pack(fill="both")

        self.hide_browser_button = HideBrowserButtonFrame(
            command=self.on_hide_browser_btn_click
        )
        self.hide_browser_button.pack(fill="both")

        self.stack_browsers_button = StackBrowsersButtonFrame(
            command=self.on_stack_browsers_btn_click
        )
        self.stack_browsers_button.pack(fill="both")

        self.console_frame = ConsoleFrame()
        self.console_frame.pack(fill="both", expand=True)

        # logger
        handler = TkinterHandler(self.tickets)
        handler.setLevel(logging.INFO)
        # GUI loop updates gui from tickets and populates state value
        self.after(100, self.gui_loop)

    def setup_global_keyboard_navigation(self):
        """Set up global keyboard navigation for the entire GUI"""
        self.bind_all("<KeyPress>", self.on_global_key_press)
        self.focus_set()

        # Ensure main window stays focused when clicking on other widgets
        self.bind("<FocusIn>", lambda e: self.focus_set())

        # Bind Tab events specifically to ensure they're handled globally
        self.bind_all("<Tab>", self.on_tab_key)
        self.bind_all("<Shift-Tab>", self.on_shift_tab_key)

    def on_tab_key(self, event: Any):
        """Handle Tab key for section navigation"""
        self.navigate_between_sections(True)
        return "break"

    def on_shift_tab_key(self, event: Any):
        """Handle Shift+Tab key for section navigation"""
        self.navigate_between_sections(True)
        return "break"

    def on_global_key_press(self, event: Any):
        """Handle global keyboard navigation between sections"""
        # Tab keys are handled by dedicated handlers, not here

        # Handle Enter key activation
        if event.keysym == "Return" or event.keysym == "KP_Enter":
            self.activate_current_section()
            return "break"

        # If we're in the workers section and it has items, handle listbox navigation
        if (
            self.current_section == "buttons"
            and self.workers_frame.browser_bot_title_pairs
        ):
            return self.handle_workers_navigation(event)

        # Handle navigation between sections
        if event.keysym == "Up" or event.keysym == "Down":
            self.navigate_between_sections(event.keysym == "Up")
            return "break"

    def handle_workers_navigation(self, event: Any):
        """Handle keyboard navigation within the workers listbox"""
        current_index = self.workers_frame.get_current_selection()
        max_index = len(self.workers_frame.browser_bot_title_pairs) - 1

        if event.keysym == "Up":
            new_index = max(0, current_index - 1)
            self.workers_frame.set_selection(new_index)
            return "break"

        elif event.keysym == "Down":
            new_index = min(max_index, current_index + 1)
            self.workers_frame.set_selection(new_index)
            return "break"

    def navigate_between_sections(self, up: bool):
        """Navigate between the three button sections"""
        sections = ["buttons", "reset", "hide_browser", "stack_browsers"]
        current_index = sections.index(self.current_section)

        if up:
            new_index = (current_index - 1) % len(sections)
        else:
            new_index = (current_index + 1) % len(sections)

        self.set_current_section(sections[new_index])

    def set_current_section(self, section: str):
        if self.current_section == "reset":
            self.reset_button.unhighlight()
        elif self.current_section == "hide_browser":
            self.hide_browser_button.unhighlight()
        elif self.current_section == "stack_browsers":
            self.stack_browsers_button.unhighlight()
        elif (
            self.current_section == "buttons"
            and self.workers_frame.browser_bot_title_pairs
        ):
            pass

        self.current_section = section

        # Highlight new section and ensure main window has focus
        if section == "reset":
            self.reset_button.highlight()
            self.focus_set()
        elif section == "hide_browser":
            self.hide_browser_button.highlight()
            self.focus_set()
        elif section == "stack_browsers":
            self.stack_browsers_button.highlight()
            self.focus_set()
        elif section == "buttons" and self.workers_frame.browser_bot_title_pairs:
            # Set focus to the listbox and select first item
            self.workers_frame.listbox.focus_set()
            self.workers_frame.set_selection(0)

    def activate_current_section(self):
        """Activate the currently focused section"""
        # Ensure main window has focus before activation
        self.focus_set()

        if self.current_section == "reset":
            self.on_reset_btn_click()
        elif self.current_section == "hide_browser":
            self.on_hide_browser_btn_click()
        elif self.current_section == "stack_browsers":
            self.on_stack_browsers_btn_click()
        elif (
            self.current_section == "buttons"
            and self.workers_frame.browser_bot_title_pairs
        ):
            # Activate the currently selected item in the listbox
            current_index = self.workers_frame.get_current_selection()
            if current_index < len(self.workers_frame.browser_bot_title_pairs):
                self.workers_frame.on_click(
                    self.workers_frame.browser_bot_title_pairs[current_index]
                )

    def on_reset_btn_click(self):
        self.disable_btns()
        Thread(target=self._reset_worker, daemon=True).start()

    def _reset_worker(self):
        self.browser_bot_title_pairs = self.find_all_browser_bot_title_pairs()
        self.tickets.put(
            LogTicket("Resetting position of browser and bot...\n", "INFO")
        )
        for browser_title, bot_title in self.browser_bot_title_pairs:
            try:
                focus_browser_bot(browser_title, bot_title)
            except WindowNotFoundError as e:
                self.tickets.put(LogTicket(f"Error: {e}\n", "ERROR"))

        self.tickets.put(LogTicket("Reset completed.\n", "INFO"))
        self.after(0, self._reset_complete)

    def _reset_complete(self):
        self.workers_frame.destroy()
        self.workers_frame = WorkersListFrame(
            self.browser_bot_title_pairs, self.tickets, self.on_reset_btn_click
        )
        self.workers_frame.pack(fill="both", before=self.reset_button)

        # Reset keyboard navigation to workers section if there are workers
        if self.workers_frame.browser_bot_title_pairs:
            self.set_current_section("buttons")
        else:
            self.set_current_section("reset")
        self.enable_btns()

    def gui_loop(self):
        # Thread safe GUI update
        while not self.tickets.empty():
            ticket = self.tickets.get()
            if isinstance(ticket, LogTicket):
                if self.console_frame.length > 10_000:
                    self.console_frame.text.delete("1.0", "1.end+1c")
                self.console_frame.text.insert(tk.END, ticket.value, ticket.color)
                self.console_frame.length += 1

        self.after(100, self.gui_loop)

    def find_all_browser_bot_title_pairs(self):
        self.tickets.put(LogTicket("Getting all browser bot title pairs...\n", "INFO"))
        browser_bot_title_pairs = get_browser_bot_title_pair()
        browser_bot_title_pairs = sorted(browser_bot_title_pairs, key=lambda x: x[1])
        self.tickets.put(
            LogTicket(f"Found {len(browser_bot_title_pairs)} pairs.\n", "INFO")
        )
        return browser_bot_title_pairs

    def on_hide_browser_btn_click(self):
        self.disable_btns()
        Thread(target=self._hide_browser_worker, daemon=True).start()

    def _hide_browser_worker(self):
        self.tickets.put(LogTicket("Hiding all the browsers...\n", "INFO"))
        for browser_title, _ in self.browser_bot_title_pairs:
            try:
                focus_window(browser_title, 776, 0, True)
            except WindowNotFoundError as e:
                self.tickets.put(LogTicket(f"Error: {e}\n", "ERROR"))
        self.tickets.put(LogTicket("Success.\n", "INFO"))
        self.after(0, self.enable_btns)

    def on_stack_browsers_btn_click(self):
        self.disable_btns()
        Thread(target=self._stack_browsers_worker, daemon=True).start()

    def _stack_browsers_worker(self):
        self.tickets.put(
            LogTicket("Minimizing bots and stacking browsers...\n", "INFO")
        )
        stack_browsers(self.browser_bot_title_pairs)
        self.tickets.put(LogTicket("Success.\n", "INFO"))
        self.after(0, self.enable_btns)

    def disable_btns(self):
        self.workers_frame.disable()
        self.reset_button.disable()
        self.hide_browser_button.disable()
        self.stack_browsers_button.disable()

    def enable_btns(self):
        self.workers_frame.enable()
        self.reset_button.enable()
        self.hide_browser_button.enable()
        self.stack_browsers_button.enable()


def main_thread(gui: GUI):
    # add an event thread to listen to GUI changes
    event_queue = Queue[Event]()
    gui.event_queues.append(event_queue)

    # to update the GUI with thread safety add tickets
    time.sleep(1)

    # to read the changes made from GUI, check event_queue
    while True:
        # empty all event queue
        while True:
            try:
                print("MainThread:", event_queue.get_nowait())
            except Empty:
                break
        time.sleep(0.1)


def main():
    gui = GUI()
    Thread(target=main_thread, args=(gui,), daemon=True).start()
    gui.mainloop()


if __name__ == "__main__":
    main()
