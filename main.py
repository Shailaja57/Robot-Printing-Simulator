
import tkinter as tk
from tkinter import messagebox


class RobotPrinter:
    """Handles robot movement and printing command generation."""

    def __init__(self, slots, word, start):
        self.slots = slots
        self.word = word.upper()
        self.start = start

        self.position = start
        self.printed = {}
        self.actions = []
        self.movements = 0
        self.index = 0

    def generate_commands(self):
        """Generate movement and printing commands."""

        self.actions = []

        left_distance = self.start - 1
        right_distance = self.slots - self.start

        # Select the nearest endpoint.
        if left_distance <= right_distance:
            direction = "LEFT"
            pos = self.start

            # Move towards the left endpoint.
            while pos > 1:
                pos -= 1
                self.actions.append(("move", pos, "LEFT"))

            # Print characters from left to right.
            for i, char in enumerate(self.word):
                self.actions.append(("print", pos, char))

                if i < len(self.word) - 1:
                    pos += 1
                    self.actions.append(("move", pos, "RIGHT"))

        else:
            direction = "RIGHT"
            pos = self.start

            # Move towards the right endpoint.
            while pos < self.slots:
                pos += 1
                self.actions.append(("move", pos, "RIGHT"))

            # Print characters from right to left.
            for i in range(len(self.word) - 1, -1, -1):
                self.actions.append(("print", pos, self.word[i]))

                if i > 0:
                    pos -= 1
                    self.actions.append(("move", pos, "LEFT"))

        return direction

    def reset(self):
        """Reset robot state for a new simulation."""

        self.position = self.start
        self.printed = {}
        self.movements = 0
        self.index = 0


class RobotSimulatorApp:

    def __init__(self, root):

        self.root = root
        self.root.title("Smart Robot Printing Simulator")
        self.root.geometry("950x720")
        self.root.configure(bg="#101827")

        self.robot = None
        self.slot_width = 0
        self.track_start = 0

        self.paused = False
        self.after_id = None
        self.animation_delay = 500

        self.create_interface()

    # ---------------- INTERFACE ----------------

    def create_interface(self):

        tk.Label(
            self.root,
            text="SMART ROBOT PRINTING SIMULATOR",
            font=("Arial", 21, "bold"),
            bg="#101827",
            fg="white"
        ).pack(pady=20)

        tk.Label(
            self.root,
            text="Optimized movement and automated word printing",
            font=("Arial", 11),
            bg="#101827",
            fg="#9CA3AF"
        ).pack(pady=2)

        # Input panel
        panel = tk.Frame(
            self.root,
            bg="#1E293B",
            padx=20,
            pady=15
        )
        panel.pack(pady=20)

        self.slots_entry = self.make_input(
            panel, "Total Slots", "10", 0
        )

        self.word_entry = self.make_input(
            panel, "Word", "HELLO", 1
        )

        self.start_entry = self.make_input(
            panel, "Starting Position", "6", 2
        )

        # Start button
        self.start_button = tk.Button(
            panel,
            text="START SIMULATION",
            command=self.start_simulation,
            bg="#2563EB",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=15,
            pady=9,
            relief="flat"
        )
        self.start_button.grid(
            row=0, column=3, rowspan=2, padx=15
        )

        # Reset button
        self.reset_button = tk.Button(
            panel,
            text="RESET",
            command=self.reset_simulation,
            bg="#475569",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=20,
            pady=8,
            relief="flat"
        )
        self.reset_button.grid(
            row=2, column=3, padx=15, pady=8
        )

        # Pause / Resume button
        self.pause_button = tk.Button(
            panel,
            text="PAUSE",
            command=self.toggle_pause,
            bg="#D97706",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=20,
            pady=8,
            relief="flat",
            state="disabled"
        )
        self.pause_button.grid(
            row=2, column=2, padx=10, pady=8
        )

        # Robot movement track
        self.canvas = tk.Canvas(
            self.root,
            width=880,
            height=260,
            bg="#1E293B",
            highlightthickness=0
        )
        self.canvas.pack(pady=15)

        # Status message
        self.status = tk.Label(
            self.root,
            text="Enter details and start the simulation.",
            font=("Arial", 12, "bold"),
            bg="#101827",
            fg="#38BDF8"
        )
        self.status.pack(pady=8)

        # Statistics panel
        stats = tk.Frame(
            self.root,
            bg="#101827"
        )
        stats.pack(pady=15)

        self.position_label = self.make_stat(
            stats, "Position", "0"
        )

        self.movement_label = self.make_stat(
            stats, "Movements", "0"
        )

        self.direction_label = self.make_stat(
            stats, "Direction", "-"
        )

        # Printed word
        self.output = tk.Label(
            self.root,
            text="Printed Word: ",
            font=("Arial", 15, "bold"),
            bg="#101827",
            fg="#34D399"
        )
        self.output.pack(pady=15)

        self.draw_empty_track(10, 6)

    # ---------------- INPUT FIELDS ----------------

    def make_input(self, parent, label, default, column):

        frame = tk.Frame(
            parent,
            bg="#1E293B"
        )

        frame.grid(
            row=column,
            column=0,
            padx=12,
            pady=5
        )

        tk.Label(
            frame,
            text=label,
            bg="#1E293B",
            fg="white",
            font=("Arial", 9)
        ).pack(anchor="w")

        entry = tk.Entry(
            frame,
            width=15,
            font=("Arial", 11),
            justify="center"
        )

        entry.insert(0, default)
        entry.pack(pady=4)

        return entry

    # ---------------- STATISTICS ----------------

    def make_stat(self, parent, title, value):

        frame = tk.Frame(
            parent,
            bg="#1E293B",
            padx=25,
            pady=12
        )

        frame.pack(
            side="left",
            padx=10
        )

        tk.Label(
            frame,
            text=title,
            bg="#1E293B",
            fg="#94A3B8"
        ).pack()

        label = tk.Label(
            frame,
            text=value,
            bg="#1E293B",
            fg="white",
            font=("Arial", 16, "bold")
        )

        label.pack()

        return label

    # ---------------- DRAW TRACK ----------------

    def draw_empty_track(self, slots, start):

        self.canvas.delete("all")

        width = 840
        self.track_start = 30
        self.slot_width = width / slots

        self.canvas.create_text(
            440,
            30,
            text="ROBOT MOVEMENT TRACK",
            fill="white",
            font=("Arial", 13, "bold")
        )

        for i in range(1, slots + 1):

            x = self.track_start + (
                i - 1
            ) * self.slot_width

            self.canvas.create_rectangle(
                x, 105,
                x + self.slot_width, 165,
                outline="#64748B",
                fill="#334155",
                width=2
            )

            self.canvas.create_text(
                x + self.slot_width / 2,
                180,
                text=str(i),
                fill="white",
                font=("Arial", 9)
            )

        self.draw_robot(start, slots)

    # ---------------- DRAW ROBOT ----------------

    def draw_robot(self, position, slots):

        x = self.track_start + (
            position - 0.5
        ) * self.slot_width

        self.canvas.create_oval(
            x - 17, 65,
            x + 17, 99,
            fill="#F59E0B",
            outline="white",
            width=2
        )

        self.canvas.create_text(
            x,
            82,
            text="R",
            fill="#111827",
            font=("Arial", 12, "bold")
        )

        self.canvas.create_line(
            x, 99,
            x, 105,
            fill="#F59E0B",
            width=3
        )

    # ---------------- START SIMULATION ----------------

    def start_simulation(self):

        try:

            slots = int(self.slots_entry.get())
            start = int(self.start_entry.get())
            word = self.word_entry.get().strip()

            if slots < 2 or slots > 30:
                raise ValueError(
                    "Choose between 2 and 30 slots."
                )

            if not word:
                raise ValueError(
                    "Please enter a word."
                )

            if len(word) > slots:
                raise ValueError(
                    "Word cannot exceed the number of slots."
                )

            if not word.isalpha():
                raise ValueError(
                    "Please enter letters only."
                )

            if start < 1 or start > slots:
                raise ValueError(
                    "Starting position is outside the track."
                )

            # Create robot
            self.robot = RobotPrinter(
                slots, word, start
            )

            self.robot.reset()

            direction = self.robot.generate_commands()

            self.robot.position = start

            self.paused = False
            self.after_id = None

            self.direction_label.config(
                text=direction
            )

            self.position_label.config(
                text=str(start)
            )

            self.movement_label.config(
                text="0"
            )

            self.output.config(
                text="Printed Word: "
            )

            self.draw_empty_track(
                slots, start
            )

            self.start_button.config(
                state="disabled"
            )

            self.pause_button.config(
                state="normal",
                text="PAUSE"
            )

            self.status.config(
                text="Robot simulation started!"
            )

            self.animate()

        except ValueError as error:

            messagebox.showerror(
                "Invalid Input",
                str(error)
            )

    # ---------------- ANIMATION ----------------

    def animate(self):

        if self.paused:
            return

        if self.robot is None:
            return

        if self.robot.index >= len(
            self.robot.actions
        ):

            self.finish_simulation()
            return

        action = self.robot.actions[
            self.robot.index
        ]

        self.robot.index += 1

        if action[0] == "move":

            _, position, direction = action

            self.robot.position = position
            self.robot.movements += 1

            self.status.config(
                text="Robot moving " + direction
            )

        elif action[0] == "print":

            _, position, char = action

            self.robot.printed[position] = char

            self.status.config(
                text="Printing character: " + char
            )

        self.position_label.config(
            text=str(self.robot.position)
        )

        self.movement_label.config(
            text=str(self.robot.movements)
        )

        self.redraw_track()

        printed = "".join(
            self.robot.printed[position]
            for position in sorted(
                self.robot.printed
            )
        )

        self.output.config(
            text="Printed Word: " + printed
        )

        # Schedule the next animation step
        self.after_id = self.root.after(
            self.animation_delay,
            self.animate
        )

    # ---------------- PAUSE / RESUME ----------------

    def toggle_pause(self):

        if self.robot is None:
            return

        if not self.paused:

            self.paused = True

            # Cancel pending animation callback
            if self.after_id is not None:

                self.root.after_cancel(
                    self.after_id
                )

                self.after_id = None

            self.pause_button.config(
                text="RESUME"
            )

            self.status.config(
                text="Simulation Paused"
            )

        else:

            self.paused = False

            self.pause_button.config(
                text="PAUSE"
            )

            self.status.config(
                text="Simulation Resumed"
            )

            self.animate()

    # ---------------- REDRAW TRACK ----------------

    def redraw_track(self):

        self.canvas.delete("all")

        slots = self.robot.slots
        width = 840

        self.track_start = 30
        self.slot_width = width / slots

        self.canvas.create_text(
            440,
            30,
            text="ROBOT MOVEMENT TRACK",
            fill="white",
            font=("Arial", 13, "bold")
        )

        for i in range(1, slots + 1):

            x = self.track_start + (
                i - 1
            ) * self.slot_width

            color = (
                "#059669"
                if i in self.robot.printed
                else "#334155"
            )

            self.canvas.create_rectangle(
                x, 105,
                x + self.slot_width, 165,
                fill=color,
                outline="#94A3B8",
                width=2
            )

            if i in self.robot.printed:

                self.canvas.create_text(
                    x + self.slot_width / 2,
                    135,
                    text=self.robot.printed[i],
                    fill="white",
                    font=("Arial", 14, "bold")
                )

            self.canvas.create_text(
                x + self.slot_width / 2,
                180,
                text=str(i),
                fill="white",
                font=("Arial", 9)
            )

        self.draw_robot(
            self.robot.position,
            slots
        )

    # ---------------- FINISH SIMULATION ----------------

    def finish_simulation(self):

        self.after_id = None

        self.status.config(
            text="SIMULATION COMPLETED SUCCESSFULLY!"
        )

        self.start_button.config(
            state="normal"
        )

        self.pause_button.config(
            state="disabled",
            text="PAUSE"
        )

        self.paused = False

    # ---------------- RESET SIMULATION ----------------

    def reset_simulation(self):

        # Cancel any pending animation
        if self.after_id is not None:

            self.root.after_cancel(
                self.after_id
            )

            self.after_id = None

        if self.robot is not None:

            slots = self.robot.slots
            start = self.robot.start

        else:

            slots = 10
            start = 6

        self.robot = None
        self.paused = False

        self.start_button.config(
            state="normal"
        )

        self.pause_button.config(
            state="disabled",
            text="PAUSE"
        )

        self.position_label.config(
            text="0"
        )

        self.movement_label.config(
            text="0"
        )

        self.direction_label.config(
            text="-"
        )

        self.output.config(
            text="Printed Word: "
        )

        self.status.config(
            text="Simulation reset."
        )

        self.draw_empty_track(
            slots, start
        )


# ---------------- MAIN PROGRAM ----------------

if __name__ == "__main__":

    root = tk.Tk()

    app = RobotSimulatorApp(root)

    root.mainloop()
