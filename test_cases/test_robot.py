
import unittest
import sys
from pathlib import Path

# Add the main project folder to Python's import path.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from main import RobotPrinter


class TestRobotPrinter(unittest.TestCase):

    def test_left_strategy(self):
        robot = RobotPrinter(10, "CAT", 2)

        self.assertEqual(
            robot.selected_direction, "LEFT"
        )

    def test_right_strategy(self):
        robot = RobotPrinter(10, "HELLO", 6)

        self.assertEqual(
            robot.selected_direction, "RIGHT"
        )

    def test_left_movement_calculation(self):
        robot = RobotPrinter(10, "CAT", 2)

        self.assertEqual(
            robot.analysis["left"], 3
        )

    def test_right_movement_calculation(self):
        robot = RobotPrinter(10, "CAT", 9)

        self.assertEqual(
            robot.analysis["right"], 3
        )

    def test_tie_selects_left(self):
        robot = RobotPrinter(9, "CAT", 5)

        self.assertEqual(
            robot.selected_direction, "LEFT"
        )

    def test_movement_count_matches_commands(self):
        robot = RobotPrinter(10, "HELLO", 6)

        movement_commands = sum(
            1 for action in robot.actions
            if action[0] == "MOVE"
        )

        self.assertEqual(
            movement_commands,
            robot.calculate_movements(
                robot.selected_direction
            )
        )

    def test_printing_order(self):
        robot = RobotPrinter(10, "HELLO", 6)

        printed = {
            action[1]: action[2]
            for action in robot.actions
            if action[0] == "PRINT"
        }

        result = "".join(
            printed[position]
            for position in sorted(printed)
        )

        self.assertEqual(result, "HELLO")

    def test_all_characters_are_printed(self):
        robot = RobotPrinter(15, "PYTHON", 3)

        characters = [
            action[2]
            for action in robot.actions
            if action[0] == "PRINT"
        ]

        self.assertEqual(
            sorted(characters),
            sorted("PYTHON")
        )

    def test_invalid_slots(self):
        with self.assertRaises(ValueError):
            RobotPrinter(1, "CAT", 1)

    def test_invalid_starting_position(self):
        with self.assertRaises(ValueError):
            RobotPrinter(10, "CAT", 11)

    def test_word_exceeds_slots(self):
        with self.assertRaises(ValueError):
            RobotPrinter(3, "HELLO", 2)

    def test_empty_word(self):
        with self.assertRaises(ValueError):
            RobotPrinter(10, "", 5)

    def test_non_alphabetic_word(self):
        with self.assertRaises(ValueError):
            RobotPrinter(10, "HELLO123", 5)

    def test_reset(self):
        robot = RobotPrinter(10, "CAT", 2)

        robot.position = 5
        robot.movements = 4
        robot.index = 3
        robot.printed = {1: "C"}

        robot.reset()

        self.assertEqual(robot.position, 2)
        self.assertEqual(robot.movements, 0)
        self.assertEqual(robot.index, 0)
        self.assertEqual(robot.printed, {})


if __name__ == "__main__":
    unittest.main(verbosity=2)
