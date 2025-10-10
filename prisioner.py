class Prisioner:
    def __init__(self, comida, initial_position):
        self.comida = comida
        self.position = initial_position
        self.path = [initial_position]
        self.is_alive = True
    
    def andar(self, new_position):
        self.comida -= 1
        self.position = new_position
        self.path.append(new_position)

    def die(self):
        self.is_alive = False

    def get_position(self):
        return self.position
    
    def starved(self):
        return self.comida <= 0
    