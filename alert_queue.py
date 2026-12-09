class AlertQueue:
    def __init__(self):
        self.heap = []
        self.count = 0          # tie-breaker: goes up on every push

    def is_empty(self):
        return len(self.heap) == 0

    def __len__(self):
        return len(self.heap)

    def push(self, priority, alert):
        # 1. Add to the end, 2. sift it up into place
        self.heap.append((priority, self.count, alert))
        self.count += 1
        self._percolate_up(len(self.heap) - 1)                 # index of the item you just added

    def peek(self):
        # Return the most urgent alert without removing it (None if empty)
        if self.is_empty():
            return None
        top = self.heap[0]
        return top[0], top[2]

    def pop(self):
        # 1. Save the root, 2. move the last item to the root,
        # 3. percolate it down, 4. return the saved root
        if self.is_empty():
            return None
        top = self.heap[0]
        last = self.heap.pop()             # removes the last item
        if self.heap:                      # if anything is left...
            self.heap[0] = last
            self._percolate_down(0)
        return top[0], top[2]              # (priority, alert)

    def _percolate_up(self, i):
        # While not at the root and smaller than parent: swap with parent
        while i > 0:
            parent = (i - 1)//2
            if self.heap[i] < self.heap[parent]:
                self.heap[i], self.heap[parent] = self.heap[parent], self.heap[i]
                i = parent 
            else:
                break

    def _percolate_down(self, i):
        # Swap with the smaller child until both children are bigger (or none exist)
        n = len(self.heap)
        while True:
            smallest = i
            left = (2 * i) + 1
            right =  (2 * i) + 2
            if left < n and self.heap[left] < self.heap[smallest]:
                smallest = left
            if right < n and self.heap[right] < self.heap[smallest]:
                smallest = right
            if smallest == i:
                break
            # swap i and smallest, then keep going from smallest
            self.heap[i], self.heap[smallest] = self.heap[smallest], self.heap[i]
            i = smallest