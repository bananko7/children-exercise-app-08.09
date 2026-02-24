

import os
import sys
import winsound
import tkinter as tk
from tkinter import simpledialog, messagebox
from PIL import Image, ImageTk
"""Self-contained GUI app: uses winsound (WAV) for audio to allow a single EXE build."""

def check_password():
    password = simpledialog.askstring("Password Required", "Enter password:", show='*')
    if password == "1234":
        return True
    else:
        messagebox.showerror("Error", "Incorrect password!")
        return False

def _log(msg: str) -> None:
    try:
        log_path = os.path.join(os.path.expanduser("~"), "ChildrenExerciseApp.log")
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(msg + "\n")
    except Exception:
        pass


def play_audio(file_path: str) -> None:
    """Play WAV audio asynchronously; silently ignore if file missing."""
    try:
        if os.path.exists(file_path):
            # Stop any current sound then play new one
            winsound.PlaySound(None, winsound.SND_PURGE)
            winsound.PlaySound(file_path, winsound.SND_FILENAME | winsound.SND_ASYNC)
        else:
            # Fallback to a simple beep and log the issue
            winsound.MessageBeep()
            _log(f"Audio file not found: {file_path}")
    except Exception:
        # Ignore audio errors to avoid interrupting UX
        winsound.MessageBeep()


def main():
    root = tk.Tk()
    root.attributes('-fullscreen', True)
    root.withdraw()  # Hide main window until password is entered
    while not check_password():
        pass
    root.deiconify()  # Show main window
    root.title("Children Exercise App")
    # Add Windows-style close button at top right
    # Larger, red, rectangular close button like VSCode
    close_btn = tk.Button(
        root,
        text="✕",
        command=root.destroy,
        font=("Segoe UI", 24, "bold"),
        bg="#E81123",  # VSCode/Windows close button red
        fg="white",
        activebackground="#F1707A",
        activeforeground="white",
        relief="flat",
        bd=0,
        width=4,
        height=1,  # 30% of previous height (was 2)
        padx=10,
        pady=0
    )
    close_btn.place(relx=1.0, rely=0.0, anchor="ne", x=-20, y=20)
    # Ensure close button stays on top of other widgets
    close_btn.lift()
    root.bind("<Configure>", lambda e: close_btn.lift())

    # Container for screen 1 content
    content_frame = tk.Frame(root)
    content_frame.pack(fill="both", expand=True)

    caption = tk.Label(
        content_frame,
        text="Кликни върху кошницата, в която има най-много ябълки",
        font=("Arial", 28),
        wraplength=900,
        justify="center"
    )
    caption.pack(pady=90)

    # Create a frame to center the buttons
    center_frame = tk.Frame(content_frame)
    center_frame.pack(expand=True)

    # Feedback caption below the images
    feedback_label = tk.Label(
        content_frame,
        text="",
        font=("Arial", 28),
        justify="center"
    )
    feedback_label.pack(pady=20)

    # Load images and create buttons
    image_files = ["2apples.png", "4apples.png", "6apples.png"]
    image_buttons = []
    images = []  # Keep references to avoid garbage collection
    max_size = 350
    # Resolve resources both in dev and in PyInstaller bundle
    def resource_path(*relative_parts: str) -> str:
        base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
        return os.path.join(base, *relative_parts)

    # Use WAV to keep the executable self-contained (winsound supports WAV only)
    audio_files = [
        resource_path("audio", "o_ne_opitai_pak.wav"),
        resource_path("audio", "o_ne_opitai_pak.wav"),
        resource_path("audio", "bravo_uspq.wav"),
    ]
    for idx, img_file in enumerate(image_files):
        img_path = resource_path("images", img_file)
        pil_img = Image.open(img_path)
        # Preserve aspect ratio, fit within max_size
        w, h = pil_img.size
        if w > h:
            new_w = max_size
            new_h = int(h * max_size / w)
        else:
            new_h = max_size
            new_w = int(w * max_size / h)
        pil_img = pil_img.resize((new_w, new_h), Image.LANCZOS)
        tk_img = ImageTk.PhotoImage(pil_img)
        images.append(tk_img)
        def on_click(i=idx):
            # Update feedback caption according to selection
            if i in (0, 1):
                feedback_label.config(text="О не, опитай пак", fg="#E81123")
                forward_btn.config(state="disabled")
            else:
                feedback_label.config(text="Браво, успя!", fg="#107C10")
                # Enable forward button only on correct selection (third button)
                forward_btn.config(state="normal")
            # Attempt audio playback (silently ignore errors)
            play_audio(audio_files[i])
        btn = tk.Button(center_frame, image=tk_img, command=lambda i=idx: on_click(i), bd=2, relief="raised")
        btn.pack(side="left", padx=60)
        image_buttons.append(btn)

    # Forward button on the right edge, vertically centered
    second_frame = None
    def forward_action():
        nonlocal second_frame
        # Hide first screen content and forward button
        content_frame.pack_forget()
        forward_btn.place_forget()
        # Create second screen lazily
        if second_frame is None:
            second_frame = tk.Frame(root)
            second_label = tk.Label(
                second_frame,
                text="Следващ екран",
                font=("Arial", 36)
            )
            second_label.pack(expand=True)
        second_frame.pack(fill="both", expand=True)
        # Keep close button visible over the new frame
        close_btn.lift()

    forward_btn = tk.Button(
        root,
        text="→",
        font=("Segoe UI", 28, "bold"),
        bg="#0078D4",
        fg="white",
        activebackground="#106EBE",
        activeforeground="white",
        relief="flat",
        bd=0,
        width=1,   # slimmer
        height=4,  # taller
        command=forward_action,
        padx=4,
        pady=12,
        state="disabled",  # start disabled
    )
    forward_btn.place(relx=1.0, rely=0.5, anchor="e", x=-20)

    root.mainloop()

if __name__ == "__main__":
    main()
