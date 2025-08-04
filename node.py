from constants import NODE_NORMAL

class Node:

    def __init__(self, x, y, connections=None, node_type=NODE_NORMAL):
        self.x = x
        self.y = y
        self.connections = connections if connections else {}
        self.type = node_type

    def can_go(self, direction):
        return direction in self.connections

    def get_next(self, direction):
        return self.connections.get(direction)