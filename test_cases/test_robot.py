
import unittest
import sys
import os

# Import the robot class from main.py
sys.path.insert(
    0,
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

from main import RobotPrinter


class TestRobotPrinter(unittest.TestCase):

    def test_left_direction(self):
        robot = RobotPrinter(10, "CAT", 2)

        direction = robot.generate_commands()

        self.assertEqual(direction, "LEFT")

    def test_right_direction(self):
        robot = RobotPrinter(10, "HELLO", 6)

        direction = robot.generate_commands()

        self.assertEqual(direction, "RIGHT")

    def test_robot_starts_at_given_position(self):
        robot = RobotPrinter(10, "CAT", 5)

        self.assertEqual(robot.position, 5)

    def test_left_movement_commands(self):
        robot = RobotPrinter(10, "CAT", 2)

        robot.generate_commands()

        self.assertEqual(
            robot.actions[0],
            ("move", 1, "LEFT")
        )

    def test_character_printing(self):
        robot = RobotPrinter(10, "CAT", 2)

        robot.generate_commands()

        printed_characters = [
            action[2]
            for action in robot.actions
            if action[0] == "print"
        ]

        self.assertEqual(
            printed_characters,
            ["C", "A", "T"]
        )

    def test_right_movement_commands(self):
        robot = RobotPrinter(10, "CAT", 9)

        robot.generate_commands()

        self.assertEqual(
            robot.actions[0],
            ("move", 10, "RIGHT")
        )

    def test_reset_function(self):
        robot = RobotPrinter(10, "CAT", 2)

        robot.generate_commands()
        robot.position = 5
        robot.movements = 4

        robot.reset()

        self.assertEqual(robot.position, 2)
        self.assertEqual(robot.movements, 0)
        self.assertEqual(robot.index, 0)
        self.assertEqual(robot.printed, {})


if __name__ == "__main__":
    unittest.main()
