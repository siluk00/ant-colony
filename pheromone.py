import pygame # Imports the pygame library for creating games and multimedia applications.

class PheromoneGrid: # Defines a class to manage the pheromone trails left by ants.
    """Manages the pheromone trails for all ants."""
    def __init__(self, width, height, cell_size=20): # The constructor method, called when a PheromoneGrid object is created.
        self.cell_size = cell_size # Stores the size (in pixels) of each square cell in the grid.
        self.grid_width = width // cell_size + 1 # Calculates the number of grid cells needed to span the screen width.
        self.grid_height = height // cell_size + 1 # Calculates the number of grid cells needed to span the screen height.
        
        # Two separate grids for "food" and "home" trails
        self.food_grid = [[0] * self.grid_height for _ in range(self.grid_width)] # A 2D list to store the strength of "to-food" pheromones.
        self.home_grid = [[0] * self.grid_height for _ in range(self.grid_width)] # A 2D list to store the strength of "to-home" pheromones.
        
        self.decay_rate = 0.995  # The factor by which pheromones decrease each frame, simulating evaporation.
        self.max_strength = 500.0 # The maximum possible strength a single pheromone cell can have.

    def add_pheromone(self, x, y, p_type, strength=100): # Defines a method to add pheromone strength to a specific cell.
        """Adds pheromone strength to a grid cell."""
        grid_x, grid_y = int(x / self.cell_size), int(y / self.cell_size) # Converts world coordinates (pixels) to grid coordinates.
        if 0 <= grid_x < self.grid_width and 0 <= grid_y < self.grid_height: # Checks if the coordinates are within the grid bounds.
            grid = self.food_grid if p_type == 'food' else self.home_grid # Selects the appropriate grid ('food' or 'home') based on p_type.
            grid[grid_x][grid_y] = min(self.max_strength, grid[grid_x][grid_y] + strength) # Adds strength, capping it at the max_strength.

    def get_pheromone_values(self, x, y, p_type): # Defines a method to get pheromone strengths in the area around a point.
        """Gets pheromone strength from surrounding cells to guide the ant."""
        grid = self.food_grid if p_type == 'food' else self.home_grid # Selects the appropriate grid to read from.
        
        # Get strengths from the 9 cells around the ant's position
        values = {} # Initializes a dictionary to store the pheromone values with their relative positions.
        for dx in range(-1, 2): # Iterates through the horizontal neighborhood (-1, 0, 1).
            for dy in range(-1, 2): # Iterates through the vertical neighborhood (-1, 0, 1).
                check_x, check_y = int(x / self.cell_size) + dx, int(y / self.cell_size) + dy # Calculates the grid coordinates of the neighboring cell.
                if 0 <= check_x < self.grid_width and 0 <= check_y < self.grid_height: # Checks if the neighbor cell is within the grid.
                    values[(dx, dy)] = grid[check_x][check_y] # Stores the strength of the neighbor cell in the dictionary.
        return values # Returns the dictionary of surrounding pheromone values.

    def update(self): # Defines a method to update the state of all pheromones.
        """Applies decay to all pheromones in the grid each frame."""
        for r in range(self.grid_width): # Iterates through each row of the grid.
            for c in range(self.grid_height): # Iterates through each column of the grid.
                if self.food_grid[r][c] > 0: # Checks if there's any "food" pheromone in the cell.
                    self.food_grid[r][c] *= self.decay_rate # Reduces the pheromone strength to simulate evaporation.
                if self.home_grid[r][c] > 0: # Checks if there's any "home" pheromone in the cell.
                    self.home_grid[r][c] *= self.decay_rate # Reduces the pheromone strength to simulate evaporation.

    def draw(self, screen): # Defines a method to visualize the pheromones on the screen.
        """Draws the pheromone trails for visualization."""
        food_color = (60, 180, 60, 50)  # Defines a semi-transparent green color for food trails.
        home_color = (60, 60, 180, 50)  # Defines a semi-transparent blue color for home trails.

        for r in range(self.grid_width): # Iterates through each row of the grid.
            for c in range(self.grid_height): # Iterates through each column of the grid.
                # Draw food pheromones
                if self.food_grid[r][c] > 1: # Checks if the food pheromone is strong enough to be drawn.
                    strength = min(255, int(self.food_grid[r][c])) # Caps the strength at 255 for color alpha value.
                    surf = pygame.Surface((self.cell_size, self.cell_size), pygame.SRCALPHA) # Creates a new transparent surface for the cell.
                    surf.fill((food_color[0], food_color[1], food_color[2], strength // 2)) # Fills the surface with the color, using strength for alpha.
                    screen.blit(surf, (r * self.cell_size, c * self.cell_size)) # Draws the pheromone cell onto the main screen.
                # Note: This version only draws food pheromones. Home pheromones could be drawn similarly.

    def get_strength_at(self, x, y, p_type): # Defines a method to get the pheromone strength from a single, specific cell.
        """Gets the pheromone strength from a single grid cell."""
        grid = self.food_grid if p_type == 'food' else self.home_grid # Selects the appropriate grid to read from.
        grid_x, grid_y = int(x / self.cell_size), int(y / self.cell_size) # Converts world coordinates to grid coordinates.
        if 0 <= grid_x < self.grid_width and 0 <= grid_y < self.grid_height: # Checks if the coordinates are within the grid bounds.
            return grid[grid_x][grid_y] # Returns the strength value from that cell.
        return 0 # Returns 0 if the coordinates are outside the grid.