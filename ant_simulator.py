import pygame # Imports the pygame library for creating games and multimedia applications.
import math # Imports the math library for mathematical functions.
import random # Imports the random library for generating random numbers.
from ant import Ant # Imports the Ant class from the 'ant.py' file.
from environment import Environment # Imports the Environment class from the 'environment.py' file.
from pheromone import PheromoneGrid # Imports the PheromoneGrid class from the 'pheromone.py' file.

#
# -------------------- SIMULATOR CLASS (REPLACE THIS ENTIRE CLASS) --------------------
#
class AntSimulator: # Defines the main class that manages the entire simulation.
    def __init__(self): # The constructor method, called when an AntSimulator object is created.
        pygame.init() # Initializes all the imported pygame modules.
        self.width, self.height = 1280, 720 # Sets the width and height of the simulation window.
        self.screen = pygame.display.set_mode((self.width, self.height)) # Creates the display surface (the window).
        pygame.display.set_caption("Realistic Ant Ecosystem Simulator") # Sets the title of the window.
        self.clock = pygame.time.Clock() # Creates a clock object to control the frame rate.
        self.font = pygame.font.SysFont('Arial', 16) # Creates a font object for rendering text.
        
        # Colors
        self.BLACK = (20, 20, 20) # Defines the color black for drawing.
        self.BROWN = (101, 67, 33) # Defines the color brown, used for ant legs.
        self.ANT_BODY_COLOR = (120, 30, 30) # Defines the color for the ant's body.
        self.BACKGROUND_COLOR = (240, 240, 200) # Defines the background color of the simulation window.
        
        # --- List to hold all ants ---
        self.ants = [] # Initializes an empty list to store all ant objects.
        self.num_ants = 75 # Sets the number of ants to be created in the simulation.
        
        self.environment = None # Placeholder for the environment object, initialized later.
        self.pheromone_grid = None # Placeholder for the pheromone grid object, initialized later.

        self.show_hitbox = False # A boolean flag to control the visibility of ant hitboxes.
        self.running = True # A boolean flag to control the main simulation loop.
        self.setup_simulation() # Calls the method to initialize the simulation components.

    def setup_simulation(self): # Defines a method to set up or reset the simulation state.
        """Initializes the environment and creates all the ants."""
        self.environment = Environment(self.width, self.height) # Creates an instance of the Environment class.
        self.pheromone_grid = PheromoneGrid(self.width, self.height) # Creates an instance of the PheromoneGrid class.

        # --- Create a list of ants ---
        self.ants = [] # Empties the list of ants before creating new ones.
        for _ in range(self.num_ants): # Loops to create the specified number of ants.
            # Create each ant at the anthill position
            ant = Ant(self.environment.anthill_pos[0], # Creates an Ant instance at the anthill's x-coordinate.
                      self.environment.anthill_pos[1], # Creates an Ant instance at the anthill's y-coordinate.
                      scale=0.35,                       # Sets the size scale of the ant.
                      environment=self.environment, # Passes the environment object to the ant.
                      pheromone_grid=self.pheromone_grid) # Passes the pheromone grid object to the ant.
            self.ants.append(ant) # Adds the newly created ant to the list of ants.

    def run(self): # Defines the main loop of the simulation.
        while self.running: # The loop continues as long as self.running is True.
            self.handle_events() # Processes user input and events.
            self.update() # Updates the state of all simulation objects.
            self.draw() # Draws all simulation objects to the screen.
            self.clock.tick(30) # Limits the frame rate to 30 frames per second.
        pygame.quit() # Uninitializes pygame and closes the window when the loop ends.

    def handle_events(self): # Defines a method to process all events from pygame.
        for event in pygame.event.get(): # Iterates through the queue of events.
            if event.type == pygame.QUIT: # Checks if the user clicked the window's close button.
                self.running = False # Sets the running flag to False to exit the main loop.
            elif event.type == pygame.KEYDOWN: # Checks if a key has been pressed down.
                if event.key == pygame.K_h: # Checks if the pressed key was 'H'.
                    self.show_hitbox = not self.show_hitbox # Toggles the hitbox visibility flag.
                elif event.key == pygame.K_r: # Checks if the pressed key was 'R'.
                    # Regenerate the simulation
                    self.setup_simulation() # Calls setup_simulation to reset the environment and ants.

    def update(self): # Defines a method to update the game state each frame.
        """Update every ant in the list."""
        self.pheromone_grid.update() # Calls the update method for the pheromone grid to handle evaporation.

        for ant in self.ants: # Iterates through every ant in the list.
            ant.update(self.width, self.height) # Calls the update method for each ant.

    def draw(self): # Defines a method to draw everything onto the screen.
        self.screen.fill(self.BACKGROUND_COLOR) # Fills the screen with the background color, clearing the previous frame.
        self.environment.draw(self.screen) # Draws the environment (anthill, food).
        self.pheromone_grid.draw(self.screen) # Draws the pheromones on the screen.
        
        """Draw every ant in the list."""
        for ant in self.ants: # Iterates through every ant in the list.
            ant.draw(self.screen, self.BROWN, self.ANT_BODY_COLOR, self.BLACK, self.show_hitbox) # Calls the draw method for each ant.
        
        # --- Update info display for multiple ants ---
        total_food_collected = sum(ant.food_collected for ant in self.ants) # Calculates the total food collected by all ants.
        
        info_texts = [ # A list of strings containing information to display.
            f"FPS: {int(self.clock.get_fps())}", # Current frames per second.
            f"Ant Count: {len(self.ants)}", # Total number of ants currently in the simulation.
            f"Total Food Collected: {total_food_collected}", # Total food collected.
            "Press 'H' for hitbox, 'R' to regenerate" # User controls hint.
        ]
        
        for i, text in enumerate(info_texts): # Iterates through the list of info texts with their index.
            rendered = self.font.render(text, True, self.BLACK) # Renders the text string into a surface.
            self.screen.blit(rendered, (10, 10 + i * 20)) # Draws the rendered text onto the screen at a specific position.
        
        pygame.display.flip() # Updates the full display surface to the screen, showing what was drawn.

# Run the simulation
if __name__ == "__main__": # This block runs only if the script is executed directly.
    simulator = AntSimulator() # Creates an instance of the main simulator class.
    simulator.run() # Starts the simulation by calling the run method.