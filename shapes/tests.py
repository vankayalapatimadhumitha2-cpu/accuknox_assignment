from django.test import SimpleTestCase

from .rectangle import Rectangle


class RectangleTests(SimpleTestCase):
    def test_iteration_order_and_format(self):
        self.assertEqual(list(Rectangle(10, 5)), [{"length": 10}, {"width": 5}])

    def test_can_iterate_with_for_loop(self):
        out = [item for item in Rectangle(3, 4)]
        self.assertEqual(out, [{"length": 3}, {"width": 4}])

    def test_requires_ints(self):
        with self.assertRaises(TypeError):
            Rectangle("a", 2)
