class Minotaur:
    def __init__(self, initial_position, perception):
        self.position = initial_position
        self.path = [initial_position]
        self.is_alive = True
        self.perception = perception

    def get_position(self):
        return self.position
    
    def andar(self, new_position):
        if not self.is_alive:
            return
        self.position = new_position
        self.path.append(new_position)

    def detect(self, distance):
        return distance <= self.perception
    
    def die(self):
        self.is_alive = False
        