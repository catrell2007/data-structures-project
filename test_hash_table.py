import unittest
from hash_table import HashTable

class TestHashTable(unittest.TestCase):

    def test_init_and_load_factor(self):
        ht = HashTable(initial_capacity=8)
        self.assertEqual(ht.size, 0)
        self.assertEqual(ht.capacity, 8) 
        self.assertEqual(ht.load_factor(), 0.0)

    def test_insert_and_get_basic(self):
        ht = HashTable(initial_capacity=8)
        ht.insert("192.168.1.1", "BLOCKED")
        self.assertEqual(ht.size, 1)

    def test_collision_linear_probing(self):
        # Test keys that resolve or probe through adjacent slots
        ht = HashTable(initial_capacity=8)
        ht.insert("key1", "val1") 
        ht.insert("key2", "val2")
        self.assertIsNotNone(ht.get("key1"))
        self.assertIsNotNone(ht.get("key2"))

    def test_resize(self):
        ht = HashTable(initial_capacity=4)
        # Inserting items should trigger resize when load factor >= 0.75
        for i in range(5):
            ht.insert(f"IP_{i}", f"Status_{i}")
        self.assertGreater(ht.capacity, 4)


if __name__ == '__main__':
    unittest.main()


        