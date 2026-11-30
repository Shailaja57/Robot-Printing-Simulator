
import tkinter as tk
from tkinter import ttk, messagebox


# ==========================================================
# ROBOT MOVEMENT AND ALGORITHM LOGIC
# ==========================================================

class RobotPrinter:

    def __init__(self, slots, word, start):

        self.slots = slots
        self.word = word.upper()
        self.start = start

        if not isinstance(slots, int) or slots < 2 or slots > 30:
            raise ValueError("Slots must be between 2 and 30.")

        if not self.word or not self.word.isalpha():
            raise ValueError("Enter a valid word containing letters only.")

        if len(self.word) > self.slots:
            raise ValueError("Word length cannot exceed total slots.")

        if not isinstance(start, int) or not 1 <= start <= slots:
            raise ValueError("Starting position is invalid.")

        self.position = start
        self.printed = {}
        self.actions = []
        self.movements = 0
        self.index = 0

        self.analysis = self.compare_strategies()
        self.selected_direction = self.analysis["best"]

        self.generate_commands()

    # ------------------------------------------------------
    # CALCULATE MOVEMENT COST
    # ------------------------------------------------------

    def calculate_movements(self, direction):

        if direction == "LEFT":
            endpoint_distance = self.start - 1
        else:
            endpoint_distance = self.slots - self.start

        printing_distance = len(self.word) - 1

        return endpoint_distance + printing_distance

    # ------------------------------------------------------
    # COMPARE BOTH STRATEGIES
    # ------------------------------------------------------

    def compare_strategies(self):

        left_movements = self.calculate_movements("LEFT")
        right_movements = self.calculate_movements("RIGHT")

        # Select the strategy with fewer movements.
        # In case of a tie, select LEFT.

        if left_movements <= right_movements:
            best = "LEFT"
            savings = right_movements - left_movements
        else:
            best = "RIGHT"
            savings = left_movements - right_movements

        return {
            "left": left_movements,
            "right": right_movements,
            "best": best,
            "savings": savings
        }

    # ------------------------------------------------------
    # GENERATE COMMANDS FOR A STRATEGY
    # ------------------------------------------------------

    def build_strategy(self, direction):

        actions = []
        pos = self.start

        if direction == "LEFT":

            # Move to the first slot.

            while pos > 1:
                pos -= 1
                actions.append(("MOVE", pos, "LEFT"))

            # Print from left to right.

            for i, char in enumerate(self.word):

                actions.append(("PRINT", pos, char))

                if i < len(self.word) - 1:
                    pos += 1
                    actions.append(("MOVE", pos, "RIGHT"))

        else:

            # Move to the last slot.

            while pos < self.slots:
                pos += 1
                actions.append(("MOVE", pos, "RIGHT"))

            # Print from right to left.

            for i in range(len(self.word) - 1, -1, -1):

                actions.append(
                    ("PRINT", pos, self.word[i])
                )

                if i > 0:
                    pos -= 1
                    actions.append(("MOVE", pos, "LEFT"))

        return actions

    # ------------------------------------------------------
    # GENERATE OPTIMAL COMMAND SEQUENCE
    # ------------------------------------------------------

    def generate_commands(self):

        self.actions = self.build_strategy(
            self.selected_direction
        )

        actual_movements = sum(
            1 for action in self.actions
            if action[0] == "MOVE"
        )

        expected_movements = self.calculate_movements(
            self.selected_direction
        )

        if actual_movements != expected_movements:
            raise RuntimeError("Movement calculation mismatch.")

        self.reset()

        return self.actions

    # ------------------------------------------------------
    # RESET ROBOT STATE
    # ------------------------------------------------------

    def reset(self):

        self.position = self.start
        self.printed = {}
        self.movements = 0
        self.index = 0


# ==========================================================
# GRAPHICAL SIMULATOR
# ==========================================================

class RobotSimulatorApp:

    def __init__(self, root):

        self.root = root

        self.root.title(
            "Smart Robot Printing Simulator | Final Edition"
        )

        self.root.geometry("1100x850")
        self.root.minsize(950, 750)
        self.root.configure(bg="#101827")

        self.robot = None
        self.after_id = None

        self.paused = False
        self.running = False

        self.speed = tk.IntVar(value=500)

        self.track_start = 30
        self.slot_width = 0

        self.create_interface()

    # ======================================================
    # INTERFACE
    # ======================================================

    def create_interface(self):

        # Header

        tk.Label(
            self.root,
            text="SMART ROBOT PRINTING SIMULATOR",
            font=("Arial", 23, "bold"),
            bg="#101827",
            fg="white"
        ).pack(pady=(18, 4))

        tk.Label(
            self.root,
            text="INTELLIGENT MOVEMENT PLANNING AND PERFORMANCE ANALYSIS",
            font=("Arial", 10, "bold"),
            bg="#101827",
            fg="#38BDF8"
        ).pack(pady=(0, 15))

        # Input panel

        panel = tk.Frame(
            self.root,
            bg="#1E293B",
            padx=15,
            pady=12
        )

        panel.pack(fill="x", padx=25, pady=8)

        self.slots_entry = self.create_input(
            panel, "TOTAL SLOTS", "10", 0
        )

        self.word_entry = self.create_input(
            panel, "WORD TO PRINT", "HELLO", 1
        )

        self.start_entry = self.create_input(
            panel, "START POSITION", "6", 2
        )

        # Buttons

        buttons = tk.Frame(
            panel,
            bg="#1E293B"
        )

        buttons.grid(
            row=0,
            column=3,
            rowspan=3,
            padx=15
        )

        self.start_button = self.create_button(
            buttons,
            "START",
            self.start_simulation,
            "#2563EB"
        )

        self.start_button.pack(fill="x", pady=3)

        self.pause_button = self.create_button(
            buttons,
            "PAUSE",
            self.toggle_pause,
            "#D97706"
        )

        self.pause_button.pack(fill="x", pady=3)
        self.pause_button.config(state="disabled")

        self.reset_button = self.create_button(
            buttons,
            "RESET",
            self.reset_simulation,
            "#475569"
        )

        self.reset_button.pack(fill="x", pady=3)

        # Speed control

        speed_frame = tk.Frame(
            self.root,
            bg="#101827"
        )

        speed_frame.pack(pady=5)

        tk.Label(
            speed_frame,
            text="ANIMATION SPEED",
            bg="#101827",
            fg="white",
            font=("Arial", 9, "bold")
        ).pack(side="left", padx=10)

        self.speed_slider = tk.Scale(
            speed_frame,
            from_=100,
            to=1000,
            orient="horizontal",
            resolution=100,
            variable=self.speed,
            bg="#101827",
            fg="white",
            troughcolor="#334155",
            highlightthickness=0,
            length=300
        )

        self.speed_slider.pack(side="left")

        # Track canvas

        self.canvas = tk.Canvas(
            self.root,
            width=1000,
            height=240,
            bg="#1E293B",
            highlightthickness=0
        )

        self.canvas.pack(
            padx=25,
            pady=10,
            fill="x"
        )

        # Status

        self.status = tk.Label(
            self.root,
            text="READY | Enter details to begin.",
            font=("Arial", 11, "bold"),
            bg="#101827",
            fg="#38BDF8"
        )

        self.status.pack(pady=5)

        # Statistics

        stats_frame = tk.Frame(
            self.root,
            bg="#101827"
        )

        stats_frame.pack(pady=8)

        self.position_label = self.create_stat(
            stats_frame, "POSITION", "0"
        )

        self.movement_label = self.create_stat(
            stats_frame, "MOVEMENTS", "0"
        )

        self.direction_label = self.create_stat(
            stats_frame, "DIRECTION", "-"
        )

        self.progress_label = self.create_stat(
            stats_frame, "PROGRESS", "0%"
        )

        # Strategy comparison

        comparison = tk.Frame(
            self.root,
            bg="#1E293B",
            padx=15,
            pady=12
        )

        comparison.pack(
            fill="x",
            padx=25,
            pady=8
        )

        tk.Label(
            comparison,
            text="ALGORITHM COMPARISON",
            font=("Arial", 12, "bold"),
            bg="#1E293B",
            fg="white"
        ).pack(pady=(0, 8))

        comparison_row = tk.Frame(
            comparison,
            bg="#1E293B"
        )

        comparison_row.pack()

        self.left_label = tk.Label(
            comparison_row,
            text="LEFT STRATEGY: -",
            font=("Arial", 11, "bold"),
            bg="#1E293B",
            fg="#60A5FA",
            width=25
        )

        self.left_label.pack(side="left", padx=15)

        self.right_label = tk.Label(
            comparison_row,
            text="RIGHT STRATEGY: -",
            font=("Arial", 11, "bold"),
            bg="#1E293B",
            fg="#FBBF24",
            width=25
        )

        self.right_label.pack(side="left", padx=15)

        self.best_label = tk.Label(
            comparison,
            text="BEST STRATEGY: Waiting for input",
            font=("Arial", 11, "bold"),
            bg="#1E293B",
            fg="#34D399"
        )

        self.best_label.pack(pady=8)

        # Printed word

        self.output = tk.Label(
            self.root,
            text="PRINTED WORD: ",
            font=("Arial", 16, "bold"),
            bg="#101827",
            fg="#34D399"
        )

        self.output.pack(pady=8)

        # Command log

        log_frame = tk.Frame(
            self.root,
            bg="#1E293B",
            padx=10,
            pady=8
        )

        log_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=(5, 15)
        )

        tk.Label(
            log_frame,
            text="ROBOT COMMAND LOG",
            font=("Arial", 10, "bold"),
            bg="#1E293B",
            fg="white"
        ).pack(anchor="w", pady=3)

        self.command_log = tk.Text(
            log_frame,
            height=5,
            bg="#0F172A",
            fg="#CBD5E1",
            font=("Consolas", 9),
            relief="flat",
            state="disabled"
        )

        self.command_log.pack(
            fill="both",
            expand=True
        )

        self.draw_empty_track(10, 6)

    # ======================================================
    # REUSABLE INTERFACE COMPONENTS
    # ======================================================

    def create_input(self, parent, title, default, row):

        frame = tk.Frame(
            parent,
            bg="#1E293B"
        )

        frame.grid(
            row=row,
            column=0,
            padx=10,
            pady=4,
            sticky="w"
        )

        tk.Label(
            frame,
            text=title,
            bg="#1E293B",
            fg="#CBD5E1",
            font=("Arial", 9, "bold")
        ).pack(anchor="w")

        entry = tk.Entry(
            frame,
            width=17,
            font=("Arial", 11),
            justify="center"
        )

        entry.insert(0, default)
        entry.pack(pady=3)

        return entry

    def create_button(self, parent, text, command, color):

        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=color,
            fg="white",
            font=("Arial", 10, "bold"),
            padx=20,
            pady=7,
            relief="flat",
            activebackground=color,
            activeforeground="white",
            cursor="hand2"
        )

    def create_stat(self, parent, title, value):

        frame = tk.Frame(
            parent,
            bg="#1E293B",
            padx=18,
            pady=9
        )

        frame.pack(
            side="left",
            padx=6
        )

        tk.Label(
            frame,
            text=title,
            bg="#1E293B",
            fg="#94A3B8",
            font=("Arial", 8, "bold")
        ).pack()

        label = tk.Label(
            frame,
            text=value,
            bg="#1E293B",
            fg="white",
            font=("Arial", 15, "bold")
        )

        label.pack()

        return label

    # ======================================================
    # TRACK DRAWING
    # ======================================================

    def draw_empty_track(self, slots, start):

        self.canvas.delete("all")

        self.track_start = 30
        self.slot_width = 940 / slots

        self.canvas.create_text(
            500,
            25,
            text="ROBOT MOVEMENT TRACK",
            fill="white",
            font=("Arial", 13, "bold")
        )

        for i in range(1, slots + 1):

            x = self.track_start + (
                i - 1
            ) * self.slot_width

            self.canvas.create_rectangle(
                x, 95,
                x + self.slot_width, 150,
                fill="#334155",
                outline="#64748B",
                width=2
            )

            self.canvas.create_text(
                x + self.slot_width / 2,
                168,
                text=str(i),
                fill="white",
                font=("Arial", 9)
            )

        self.draw_robot(start)

    def draw_robot(self, position):

        x = self.track_start + (
            position - 0.5
        ) * self.slot_width

        self.canvas.create_line(
            x, 80,
            x, 95,
            fill="#F59E0B",
            width=4
        )

        self.canvas.create_oval(
            x - 17, 45,
            x + 17, 79,
            fill="#F59E0B",
            outline="white",
            width=2
        )

        self.canvas.create_text(
            x,
            62,
            text="R",
            fill="#111827",
            font=("Arial", 12, "bold")
        )

    def redraw_track(self):

        self.canvas.delete("all")

        slots = self.robot.slots

        self.track_start = 30
        self.slot_width = 940 / slots

        self.canvas.create_text(
            500,
            25,
            text="ROBOT MOVEMENT TRACK",
            fill="white",
            font=("Arial", 13, "bold")
        )

        for i in range(1, slots + 1):

            x = self.track_start + (
                i - 1
            ) * self.slot_width

            if i in self.robot.printed:
                color = "#059669"
            else:
                color = "#334155"

            self.canvas.create_rectangle(
                x, 95,
                x + self.slot_width, 150,
                fill=color,
                outline="#94A3B8",
                width=2
            )

            if i in self.robot.printed:

                self.canvas.create_text(
                    x + self.slot_width / 2,
                    122,
                    text=self.robot.printed[i],
                    fill="white",
                    font=("Arial", 13, "bold")
                )

            self.canvas.create_text(
                x + self.slot_width / 2,
                168,
                text=str(i),
                fill="white",
                font=("Arial", 9)
            )

        self.draw_robot(self.robot.position)

    # ======================================================
    # ALGORITHM COMPARISON DISPLAY
    # ======================================================

    def display_analysis(self):

        result = self.robot.analysis

        self.left_label.config(
            text=f"LEFT STRATEGY: {result['left']} movements"
        )

        self.right_label.config(
            text=f"RIGHT STRATEGY: {result['right']} movements"
        )

        if result["savings"] == 0:
            message = "Both strategies require equal movements."
        else:
            message = (
                f"{result['best']} is more efficient | "
                f"{result['savings']} movement(s) saved"
            )

        self.best_label.config(
            text="BEST STRATEGY: " + message
        )

    # ======================================================
    # COMMAND LOG
    # ======================================================

    def add_log(self, message):

        self.command_log.config(state="normal")

        self.command_log.insert(
            "end",
            message + "\n"
        )

        self.command_log.see("end")

        self.command_log.config(state="disabled")

    def clear_log(self):

        self.command_log.config(state="normal")
        self.command_log.delete("1.0", "end")
        self.command_log.config(state="disabled")

    # ======================================================
    # START SIMULATION
    # ======================================================

    def start_simulation(self):

        if self.running:
            return

        try:

            slots = int(self.slots_entry.get())
            start = int(self.start_entry.get())
            word = self.word_entry.get().strip()

            self.cancel_animation()

            self.robot = RobotPrinter(
                slots,
                word,
                start
            )

            self.display_analysis()

            self.paused = False
            self.running = True

            self.position_label.config(text=str(start))
            self.movement_label.config(text="0")
            self.direction_label.config(
                text=self.robot.selected_direction
            )
            self.progress_label.config(text="0%")

            self.output.config(text="PRINTED WORD: ")

            self.draw_empty_track(slots, start)

            self.clear_log()

            self.add_log(
                "SIMULATION STARTED"
            )

            self.add_log(
                f"Selected strategy: {self.robot.selected_direction}"
            )

            self.add_log(
                f"Planned movements: {len([a for a in self.robot.actions if a[0] == 'MOVE'])}"
            )

            self.start_button.config(state="disabled")
            self.pause_button.config(
                state="normal",
                text="PAUSE"
            )

            self.status.config(
                text="SIMULATION RUNNING..."
            )

            self.animate()

        except ValueError as error:

            messagebox.showerror(
                "Invalid Input",
                str(error)
            )

    # ======================================================
    # ANIMATION ENGINE
    # ======================================================

    def animate(self):

        if not self.running or self.paused:
            return

        if self.robot.index >= len(self.robot.actions):
            self.finish_simulation()
            return

        action = self.robot.actions[
            self.robot.index
        ]

        self.robot.index += 1

        if action[0] == "MOVE":

            _, position, direction = action

            self.robot.position = position
            self.robot.movements += 1

            self.status.config(
                text="ROBOT MOVING " + direction
            )

            self.add_log(
                f"MOVE {direction} -> Position {position}"
            )

        elif action[0] == "PRINT":

            _, position, char = action

            self.robot.printed[position] = char

            self.status.config(
                text=f"PRINTING CHARACTER: {char}"
            )

            self.add_log(
                f"PRINT '{char}' -> Position {position}"
            )

        self.position_label.config(
            text=str(self.robot.position)
        )

        self.movement_label.config(
            text=str(self.robot.movements)
        )

        total = len(self.robot.actions)

        progress = int(
            self.robot.index / total * 100
        ) if total else 100

        self.progress_label.config(
            text=f"{progress}%"
        )

        printed_word = "".join(
            self.robot.printed[p]
            for p in sorted(self.robot.printed)
        )

        self.output.config(
            text="PRINTED WORD: " + printed_word
        )

        self.redraw_track()

        delay = self.speed.get()

        self.after_id = self.root.after(
            delay,
            self.animate
        )

    # ======================================================
    # PAUSE AND RESUME
    # ======================================================

    def toggle_pause(self):

        if not self.running:
            return

        if not self.paused:

            self.paused = True
            self.cancel_animation()

            self.pause_button.config(
                text="RESUME"
            )

            self.status.config(
                text="SIMULATION PAUSED"
            )

        else:

            self.paused = False

            self.pause_button.config(
                text="PAUSE"
            )

            self.status.config(
                text="SIMULATION RESUMED"
            )

            self.animate()

    # ======================================================
    # CANCEL PENDING ANIMATION
    # ======================================================

    def cancel_animation(self):

        if self.after_id is not None:

            self.root.after_cancel(
                self.after_id
            )

            self.after_id = None

    # ======================================================
    # FINISH SIMULATION
    # ======================================================

    def finish_simulation(self):

        self.cancel_animation()

        self.running = False
        self.paused = False

        self.status.config(
            text="SIMULATION COMPLETED SUCCESSFULLY!"
        )

        self.pause_button.config(
            state="disabled",
            text="PAUSE"
        )

        self.start_button.config(
            state="normal"
        )

        self.progress_label.config(
            text="100%"
        )

        self.add_log(
            "SIMULATION COMPLETED"
        )

        self.add_log(
            f"Total movements: {self.robot.movements}"
        )

        self.add_log(
            f"Final word: {self.robot.word}"
        )

    # ======================================================
    # RESET SIMULATION
    # ======================================================

    def reset_simulation(self):

        self.cancel_animation()

        self.running = False
        self.paused = False
        self.robot = None

        self.start_button.config(
            state="normal"
        )

        self.pause_button.config(
            state="disabled",
            text="PAUSE"
        )

        self.position_label.config(text="0")
        self.movement_label.config(text="0")
        self.direction_label.config(text="-")
        self.progress_label.config(text="0%")

        self.output.config(
            text="PRINTED WORD: "
        )

        self.left_label.config(
            text="LEFT STRATEGY: -"
        )

        self.right_label.config(
            text="RIGHT STRATEGY: -"
        )

        self.best_label.config(
            text="BEST STRATEGY: Waiting for input"
        )

        self.status.config(
            text="READY | Simulation reset."
        )

        self.clear_log()

        try:
            slots = int(self.slots_entry.get())
            start = int(self.start_entry.get())

            if not 2 <= slots <= 30:
                raise ValueError

            if not 1 <= start <= slots:
                raise ValueError

        except ValueError:
            slots = 10
            start = 6

        self.draw_empty_track(slots, start)


# ==========================================================
# MAIN PROGRAM
# ==========================================================

if __name__ == "__main__":

    root = tk.Tk()

    app = RobotSimulatorApp(root)

    root.mainloop()
