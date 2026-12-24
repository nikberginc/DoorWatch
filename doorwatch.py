"""DoorWatch for Windows. Run normally to monitor, or with --stop to exit."""
import ctypes as ct
from ctypes import wintypes as wt
import io
import math
import queue
import struct
import sys
import threading
import time
import tkinter as tk
import wave
import winsound

import serial

PORT = "COM8"
BAUD = 9600
STALE_SECONDS = 3.0
RETRY_SECONDS = 2.0
SIZE = 50
ALERT_MS = 3500
STOP_NAME = r"Local\DoorWatch.Stop"

user32 = ct.windll.user32
kernel = ct.WinDLL("kernel32", use_last_error=True)
kernel.CreateEventW.argtypes = [ct.c_void_p, wt.BOOL, wt.BOOL, wt.LPCWSTR]
kernel.CreateEventW.restype = wt.HANDLE
kernel.SetEvent.argtypes = [wt.HANDLE]
kernel.WaitForSingleObject.argtypes = [wt.HANDLE, wt.DWORD]
kernel.CloseHandle.argtypes = [wt.HANDLE]
user32.SetWindowPos.argtypes = [wt.HWND, wt.HWND, ct.c_int, ct.c_int,
                               ct.c_int, ct.c_int, wt.UINT]


def read_session(port, stop, alerts):
    """Keep both the line buffer and the previous state local to this connection."""
    previous = None
    pending = b""
    last_valid = time.monotonic()
    while not stop.is_set():
        chunk = port.read(32)  # Bounded by the 100 ms port timeout.
        now = time.monotonic()
        if now - last_valid >= STALE_SECONDS:
            return  # Some Bluetooth drivers keep a silent COM handle open.
        if not chunk:
            continue
        lines = (pending + chunk).split(b"\n")
        pending = lines.pop()
        if len(pending) > 7:
            pending = b"!"  # Reject the entire overlong line, even across reads.
        for line in lines:
            if line.endswith(b"\r"):
                line = line[:-1]
            if line == b"READY":
                previous = None  # The Uno restarted without a COM error.
            if line not in (b"OPEN", b"CLOSED"):
                continue
            last_valid = now
            if previous == b"CLOSED" and line == b"OPEN":
                alerts.put(True)
            previous = line


def monitor(stop, alerts):
    while not stop.is_set():
        try:
            with serial.Serial(PORT, BAUD, timeout=0.1) as port:
                read_session(port, stop, alerts)
        except OSError:  # Includes PySerial's SerialException and Windows I/O errors.
            pass
        stop.wait(RETRY_SECONDS)


def make_beep():
    """A 160 ms, 740 Hz tone at 15% peak amplitude with a short fade."""
    buffer = io.BytesIO()
    rate = 22050
    length = int(rate * 0.16)
    with wave.open(buffer, "wb") as wav:
        wav.setparams((1, 2, rate, 0, "NONE", "not compressed"))
        frames = bytearray()
        for i in range(length):
            gain = min(1.0, i / 220, (length - 1 - i) / 220)
            sample = 4900 * gain * math.sin(math.tau * 740 * i / rate)
            frames.extend(struct.pack("<h", round(sample)))
        wav.writeframes(frames)
    return buffer.getvalue()


def play_beep(sound):
    try:
        # Synchronous in-memory playback runs off the GUI thread.
        winsound.PlaySound(sound, winsound.SND_MEMORY | winsound.SND_NODEFAULT)
    except RuntimeError:
        pass  # Keep the visual alert working if audio is unavailable.


class Square:
    def __init__(self, root):
        self.root = root
        self.sound = make_beep()
        self.timer = None
        root.overrideredirect(True)
        root.configure(background="#ff0000")
        root.geometry(f"{SIZE}x{SIZE}+0+0")
        root.attributes("-alpha", 0.0)
        root.update_idletasks()
        self.hwnd = int(root.wm_frame(), 16)
        self.hide()
        root.attributes("-alpha", 1.0)
        # Keep the layered Tk window click-through and unable to take focus.
        ex_style = -20
        flags = user32.GetWindowLongW(self.hwnd, ex_style)
        user32.SetWindowLongW(self.hwnd, ex_style, flags | 0x08000000 | 0x20)

    def show(self):
        if self.timer is not None:
            self.root.after_cancel(self.timer)
        x = user32.GetSystemMetrics(0) - SIZE  # Primary screen starts at (0, 0).
        # HWND_TOPMOST, SWP_NOACTIVATE | SWP_SHOWWINDOW
        user32.SetWindowPos(self.hwnd, -1, x, 0, SIZE, SIZE, 0x0010 | 0x0040)
        self.timer = self.root.after(ALERT_MS, self.hide)
        threading.Thread(target=play_beep, args=(self.sound,), daemon=True).start()

    def hide(self):
        user32.ShowWindow(self.hwnd, 0)  # SW_HIDE
        self.timer = None


def run(exit_event):
    # Request physical pixels before creating any Tk windows.
    try:
        user32.SetProcessDpiAwarenessContext(ct.c_void_p(-4))  # Per-monitor v2
    except AttributeError:
        user32.SetProcessDPIAware()
    root = tk.Tk()
    square = Square(root)
    stop = threading.Event()
    alerts = queue.SimpleQueue()
    reader = threading.Thread(target=monitor, args=(stop, alerts), daemon=True)

    def poll():
        if kernel.WaitForSingleObject(exit_event, 0) == 0:
            root.quit()
            return
        while not alerts.empty():
            alerts.get_nowait()
            square.show()
        root.after(40, poll)

    reader.start()
    try:
        root.after(0, poll)
        root.mainloop()
    finally:
        stop.set()
        reader.join(timeout=0.5)  # Bluetooth open can block while the radio is off.
        root.destroy()


def main():
    # One named event both prevents duplicate monitors and provides a quiet exit.
    event = kernel.CreateEventW(None, True, False, STOP_NAME)
    error = ct.get_last_error()
    if not event:
        raise ct.WinError(error)
    try:
        if "--stop" in sys.argv:
            kernel.SetEvent(event)
        elif error != 183:  # ERROR_ALREADY_EXISTS
            run(event)
    finally:
        kernel.CloseHandle(event)


if __name__ == "__main__":
    main()
