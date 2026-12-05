import random
from pathlib import Path
import tkinter as tk
import time

import customtkinter as ctk
from PIL import Image, ImageTk
from core.config import OS_NAMES, OS_STYLE
from core.game import SlotGame
from functions.formatting import describe_result

REEL_WIDTH = 600
CARD_WIDTH = 118
CARD_GAP = 10
CARD_STEP = CARD_WIDTH + CARD_GAP
SPIN_DURATION = 2.4
FRAME_INTERVAL = 16
ITEMS_BEFORE_WIN = 36
ITEMS_AFTER_WIN = 8

class CasinoApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("OS Casino")
        self.geometry("800x850")
        self.resizable(False, False)
        self.configure(fg_color="#0b1018")

        self.game = SlotGame()
        self._reel_offset = 0
        self._displayed_offset = 0
        self._target_offset = 0
        self._spin_started = 0
        self._winning_card = None
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=40, pady=(28, 18))
        ctk.CTkLabel(
            header, text="OS CASINO", font=ctk.CTkFont(size=34, weight="bold"),
            text_color="#f3f6fb",
        ).pack()
        ctk.CTkLabel(
            header, text="THE OPERATING SYSTEM DROP", font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#42d6b5",
        ).pack(pady=(4, 0))

        balance = ctk.CTkFrame(self, fg_color="#151e2b", corner_radius=16, border_width=1, border_color="#263548")
        balance.pack(padx=52, pady=(0, 10), fill="x")
        ctk.CTkLabel(
            balance, text="YOUR POINTS", font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#8192a8",
        ).pack(pady=(12, 0))
        self.score_label = ctk.CTkLabel(
            balance, text="0", font=ctk.CTkFont(size=30, weight="bold"),
            text_color="#f3f6fb",
        )
        self.score_label.pack(pady=(0, 12))

        reel_frame = ctk.CTkFrame(self, corner_radius=22, fg_color="#121a24", border_width=1, border_color="#29384b")
        reel_frame.pack(padx=38, pady=18, fill="x")
        ctk.CTkLabel(
            reel_frame, text="CASE CONTENTS", font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#8da0b7",
        ).pack(pady=(15, 0))
        self.reel_canvas = tk.Canvas(
            reel_frame, width=REEL_WIDTH, height=192, bg="#0d141d",
            highlightthickness=0,
        )
        self.reel_canvas.pack(padx=12, pady=(8, 16))
        assets_dir = Path(__file__).parent / "assets"
        self.os_images = {}
        for name, style in OS_STYLE.items():
            with Image.open(assets_dir / style["icon"]) as source:
                image = source.copy()
            image.thumbnail((70, 70))
            self.os_images[name] = ImageTk.PhotoImage(image)
        self._draw_reel(["Linux", "Windows", "FreeBSD", "macOS", "OpenBSD", "NetBSD"] * 2)
        marker_x = REEL_WIDTH // 2
        self.reel_canvas.create_polygon(
            marker_x - 9, 4, marker_x + 9, 4, marker_x, 18,
            fill="#42d6b5", outline="", tags="marker",
        )
        self.reel_canvas.create_line(
            marker_x, 18, marker_x, 188, fill="#42d6b5", width=3, tags="marker",
        )

        self.result_label = ctk.CTkLabel(
            self, text="Ready to open?", font=ctk.CTkFont(size=17, weight="bold"),
            text_color="#dce5f1",
        )
        self.result_label.pack(pady=(5, 12))

        self.spin_button = ctk.CTkButton(
            self,
            text="OPEN CASE",
            width=260,
            height=58,
            corner_radius=14,
            fg_color="#42d6b5",
            hover_color="#2bb99a",
            text_color="#071411",
            font=ctk.CTkFont(size=19, weight="bold"),
            command=self.start_spin,
        )
        self.spin_button.pack(pady=(0, 22))

        payout_frame = ctk.CTkFrame(self, fg_color="transparent")
        payout_frame.pack(padx=45, fill="x")
        ctk.CTkLabel(
            payout_frame, text="DROP VALUES", font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#8192a8",
        ).pack(pady=(0, 8))
        payouts = ctk.CTkFrame(payout_frame, fg_color="transparent")
        payouts.pack(fill="x")
        payout_values = [("Linux", "+500"), ("FreeBSD", "+400"), ("NetBSD", "+250"),
                         ("OpenBSD", "+250"), ("macOS", "−300"), ("Windows", "−500")]
        for index, (name, value) in enumerate(payout_values):
            tile = ctk.CTkFrame(payouts, fg_color="#151e2b", corner_radius=10)
            tile.grid(row=index // 3, column=index % 3, padx=5, pady=5, sticky="ew")
            ctk.CTkLabel(
                tile, text=name, font=ctk.CTkFont(size=12, weight="bold"),
                text_color="#dce5f1",
            ).pack(pady=(8, 0))
            ctk.CTkLabel(
                tile, text=value, font=ctk.CTkFont(size=13, weight="bold"),
                text_color="#42d6b5" if value.startswith("+") else "#ff7185",
            ).pack(pady=(0, 8))
        for column in range(3):
            payouts.grid_columnconfigure(column, weight=1)

    def start_spin(self):
        self.spin_button.configure(state="disabled")
        self.result_label.configure(text="Rolling...", text_color="white")
        result, change = self.game.spin()
        sequence = (
            [random.choice(OS_NAMES) for _ in range(ITEMS_BEFORE_WIN)]
            + [result]
            + [random.choice(OS_NAMES) for _ in range(ITEMS_AFTER_WIN)]
        )
        self._reel_offset = 0
        self._draw_reel(sequence)
        self._target_offset = (
            ITEMS_BEFORE_WIN * CARD_STEP + CARD_WIDTH / 2 - REEL_WIDTH / 2
        )
        self.reel_result = (result, change)
        self._spin_started = time.perf_counter()
        self._animate()

    def _animate(self):
        elapsed = time.perf_counter() - self._spin_started
        progress = min(elapsed / SPIN_DURATION, 1)
        if progress < 1:
            eased = 1 - (1 - progress) ** 3
            self._reel_offset = self._target_offset * eased
            self._move_reel()
            self.after(FRAME_INTERVAL, self._animate)
        else:
            self._reel_offset = self._target_offset
            self._move_reel()
            result, change = self.reel_result
            if self._winning_card is not None:
                self.reel_canvas.itemconfigure(
                    self._winning_card, outline="#42d6b5", width=4
                )

            self.score_label.configure(text=str(self.game.score))
            text, color = describe_result(change)
            self.result_label.configure(text=f"{result}  •  {text}", text_color=color)
            self.spin_button.configure(state="normal")

    def _draw_reel(self, names: list[str]):
        self.reel_canvas.delete("reel")
        self._winning_card = None
        self._displayed_offset = 0
        for index, name in enumerate(names):
            x = index * CARD_STEP
            style = OS_STYLE[name]
            card = self.reel_canvas.create_rectangle(
                x, 26, x + CARD_WIDTH, 164, fill="#202b38", outline="#39495c",
                width=2, tags="reel",
            )
            if index == ITEMS_BEFORE_WIN:
                self._winning_card = card
            photo = self.os_images[name]
            self.reel_canvas.create_image(x + CARD_WIDTH // 2, 83, image=photo, tags="reel")
            self.reel_canvas.create_text(
                x + CARD_WIDTH // 2, 139, text=style["label"], fill="#edf3fa",
                font=("Arial", 10, "bold"), tags="reel",
            )
        self.reel_canvas.tag_raise("marker")
        self._move_reel()

    def _move_reel(self):
        delta = self._reel_offset - self._displayed_offset
        self.reel_canvas.move("reel", -delta, 0)
        self._displayed_offset = self._reel_offset

if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    app = CasinoApp()
    app.mainloop()
