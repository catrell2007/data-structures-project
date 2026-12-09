class HashTable:
    def __init__(self, initial_capacity=8):
        # Initalize an empty hash table
        # self.capacity: total available spots
        # self.size: count of stored key-value pairs
        # self.table: internal list initialized to None
        self.capacity = initial_capacity
        self.size = 0
        self.table = [None] * self.capacity
        



    def _hash(self, key):
        # Return the startinf array for a given key
        # Uses pythons built-in hash() modulo capacity
        return hash(key) % self.capacity 

    def load_factor(self):
        # return current load factor
        return self.size/self.capacity

    def insert(self, key, value):
        # Insert or update a key-value pair using linear probing 

        # resizes if load factor >= 0.75
        if self.load_factor() >= 0.75:
            self._resize(self.capacity * 2)

        index = self._hash(key)

        while self.table[index] != None:
            k, v = self.table[index]
            if k == key:
                self.table[index] = (key, value)
                return
            index = (index + 1) % self.capacity

        #Place in empty slot
        self.table[index] = (key, value)
        self.size += 1 
        


    def get(self, key):
        # retrieve value for key using linear probing and returns none if key isn't found
        index = self._hash(key)
        while self.table[index] != None:
            k, v = self.table[index]
            if k == key:
                self.table[index] = (k, v)
                return v
            index = (index + 1) % self.capacity
        return None 
    


    def _resize(self, new_capacity):
        # reallocates table to new_capacity and rehashes all the items
        old_table = self.table
        self.size = 0
        self.table =[None] * new_capacity
        self.capacity = new_capacity
        for slot in old_table:
            if slot != None:
                k, v = slot
                self.insert(k, v)

