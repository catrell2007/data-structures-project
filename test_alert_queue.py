import unittest
from alert_queue import AlertQueue

# Min-heap: lower number = more severe
CRITICAL, HIGH, MEDIUM, LOW = 1, 2, 3, 4


class TestAlertQueue(unittest.TestCase):

    def test_init_and_empty(self):
        """A new AlertQueue starts empty."""
        queue = AlertQueue()
        self.assertEqual(len(queue), 0)
        self.assertTrue(queue.is_empty())

    def test_push_and_peek(self):
        """peek() returns the most severe alert without removing it."""
        queue = AlertQueue()
        queue.push(LOW, "LOW: Port scan from 192.168.1.10")
        queue.push(CRITICAL, "CRITICAL: Root breach on Server A")

        self.assertEqual(queue.peek(), (CRITICAL, "CRITICAL: Root breach on Server A"))
        self.assertEqual(len(queue), 2)  # peek didn't remove anything

    def test_pop_severity_order(self):
        """Alerts come out most severe first, no matter the push order."""
        queue = AlertQueue()
        queue.push(LOW, "LOW alert")
        queue.push(CRITICAL, "CRITICAL alert")
        queue.push(HIGH, "HIGH alert")
        queue.push(MEDIUM, "MEDIUM alert")

        self.assertEqual(queue.pop(), (CRITICAL, "CRITICAL alert"))
        self.assertEqual(queue.pop(), (HIGH, "HIGH alert"))
        self.assertEqual(queue.pop(), (MEDIUM, "MEDIUM alert"))
        self.assertEqual(queue.pop(), (LOW, "LOW alert"))
        self.assertEqual(len(queue), 0)

    def test_same_priority_is_fifo(self):
        """Alerts with equal priority come out in the order they were pushed."""
        queue = AlertQueue()
        queue.push(HIGH, "first")
        queue.push(HIGH, "second")
        queue.push(HIGH, "third")

        self.assertEqual(queue.pop(), (HIGH, "first"))
        self.assertEqual(queue.pop(), (HIGH, "second"))
        self.assertEqual(queue.pop(), (HIGH, "third"))

    def test_pop_and_peek_empty(self):
        """pop() and peek() on an empty queue return None instead of crashing."""
        queue = AlertQueue()
        self.assertIsNone(queue.pop())
        self.assertIsNone(queue.peek())

    def test_len_updates(self):
        """len() goes up on push and down on pop."""
        queue = AlertQueue()
        self.assertEqual(len(queue), 0)

        queue.push(MEDIUM, "MEDIUM alert")
        self.assertEqual(len(queue), 1)
        self.assertFalse(queue.is_empty())

        queue.pop()
        self.assertEqual(len(queue), 0)
        self.assertTrue(queue.is_empty())


if __name__ == "__main__":
    unittest.main()