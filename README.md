
# Smart Robot Printing Simulator 🤖

A Python-based graphical simulation of a 1D robot printing system featuring endpoint selection, movement optimization, animated printing and algorithm comparison.

## Project Overview

The Smart Robot Printing Simulator demonstrates how a robot can move along a linear track to print a given word using an optimized movement strategy.

The program accepts the total number of slots, a word and the robot's starting position. It calculates the distance to both endpoints, compares the movement costs and selects the strategy requiring fewer movements.

The robot's movement and printing process are displayed through an interactive graphical interface.

## Features

- Animated robot movement on a numbered track
- Automatic nearest-endpoint selection
- Left and right strategy comparison
- Mathematical movement cost calculation
- Movement savings analysis
- Character-by-character printing
- Live position and movement tracking
- Animation speed adjustment
- Pause and Resume controls
- Reset and replay functionality
- Real-time command execution log
- Input validation and error handling
- Automated unit testing

## Technologies Used

- Python 3
- Tkinter
- Object-Oriented Programming
- Algorithm Design
- Python unittest

## Algorithm Explanation

The simulator evaluates two strategies.

### Left Endpoint Strategy

1. Move the robot to slot 1.
2. Print characters from left to right.
3. Move between consecutive printing positions.

### Right Endpoint Strategy

1. Move the robot to the last slot.
2. Print characters from right to left.
3. Move between consecutive printing positions.

### Movement Calculation

Left strategy:

Left movements = (Starting Position - 1) + (Word Length - 1)

Right strategy:

Right movements = (Total Slots - Starting Position) + (Word Length - 1)

The strategy with the lower movement count is selected. Ties are resolved in favour of the left strategy.

## Example

Input:

- Total Slots: 10
- Word: HELLO
- Starting Position: 6

Results:

- Left Strategy: 9 movements
- Right Strategy: 8 movements
- Selected Strategy: RIGHT
- Movement Savings: 1

## How to Run

1. Install Python 3.
2. Clone the repository.
3. Open the project folder in VS Code.
4. Run the simulator:

```bash
python main.py
```

## Run Automated Tests

Execute:

```bash
python -m unittest discover -s test_cases -v
```

The test suite checks movement calculations, strategy selection, command generation, printing order, input validation and reset functionality.

## Project Structure

```text
Robot-Printing-Simulator/
│
├── main.py
├── README.md
├── requirements.txt
├── .gitignore
│
├── screenshots/
│   ├── interface.png
│   └── simulation.png
│
└── test_cases/
    └── test_robot.py
```

## Screenshots

### Main Interface

![Main Interface](screenshots/interface.png)

### Simulation Output

![Simulation Output](screenshots/simulation.png)

## Future Scope

- Multi-axis robotic movement simulation
- Obstacle-aware movement planning
- More advanced path-planning algorithms
- Simulation performance analytics
- Hardware integration with physical robotic systems

## Author

Shailaja Saragade
