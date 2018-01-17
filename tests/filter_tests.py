import unittest
from src.filter_customers import within_limit

class TestSFilterCustomers(unittest.TestCase):

    def test_within_limit(self):
    # test with the coordinates of my house which is within the set limit
        line_near = {'longitude': '-6.258590400000003', 'latitude': '53.2760739'}
    # test with the coordinates of the Eiffel Tower
        line_far = {'longitude': '2.2944813000000295', 'latitude': '48.85837009999999'}
        self.assertTrue(within_limit(line_near, 100))
        self.assertFalse(within_limit(line_far, 100))

if __name__ == '__main__':
    unittest.main()
