import random # Imports the random library for generating random numbers.
import pygame # Imports the pygame library for creating games and multimedia applications.
import math # Imports the math library for mathematical functions.

class Environment: # Defines a class to manage the simulation world, including obstacles, food, and the anthill.
    def __init__(self, width, height): # The constructor method, called when an Environment object is created.
        self.width = width # Stores the width of the environment (and the screen).
        self.height = height # Stores the height of the environment (and the screen).
        self.obstacles = [] # Initializes an empty list to store all obstacle objects (like stones and leaves).
        self.food_sources = [] # Initializes an empty list to store all food source objects.
        self.anthill_pos = (width // 2, height // 2) # Sets the initial position of the anthill to the center of the screen.
        
        # Colors for environment elements
        self.STONE_COLOR = (120, 120, 120) # Defines the color for stone obstacles.
        self.LEAF_COLOR = (34, 139, 34) # Defines the color for leaf obstacles.
        self.FOOD_COLOR = (255, 165, 0) # Defines the color for food items.
        self.ANTHILL_COLOR = (139, 69, 19) # Defines the color for the anthill.
        
        self.generate_environment() # Calls the method to create and place all the environmental objects.

    def generate_environment(self): # Defines a method to populate the world with objects.
        self.obstacles = [] # Clears any existing obstacles.
        self.food_sources = [] # Clears any existing food sources.
        
        # Place anthill randomly but not too close to edges
        margin = 100 # Sets a minimum distance from the screen edges for placing the anthill.
        self.anthill_pos = ( # Randomizes the position of the anthill within the allowed area.
            random.randint(margin, self.width - margin), # Random x-coordinate.
            random.randint(margin, self.height - margin) # Random y-coordinate.
        )
        
        # Generate obstacles (stones and leaves)
        num_obstacles = random.randint(30, 50) # Determines a random number of obstacles to create.
        for _ in range(num_obstacles): # Loops to create each obstacle.
            self.place_random_obstacle() # Calls the method to place one obstacle.
        
        # Generate food sources
        num_food = random.randint(40, 60) # Determines a random number of food sources to create.
        for _ in range(num_food): # Loops to create each food source.
            self.place_random_food() # Calls the method to place one food source.

    def place_random_obstacle(self): # Defines a method to place a single obstacle in a valid random location.
        attempts = 0 # Counter for placement attempts to avoid an infinite loop.
        max_attempts = 50 # The maximum number of times to try placing an obstacle before giving up.
        
        while attempts < max_attempts: # Loop to find a valid position.
            obstacle_type = random.choice(['stone', 'leaf']) # Randomly chooses the type of obstacle.
            
            if obstacle_type == 'stone': # Logic for creating a stone.
                size = random.randint(15, 35) # Sets a random size (radius) for the stone.
                x = random.randint(size, self.width - size) # Random x-coordinate.
                y = random.randint(size, self.height - size) # Random y-coordinate.
                width, height = size * 2, size * 2 # Sets width and height for consistency, though unused for circle.
            else:  # Logic for creating a leaf.
                width = random.randint(25, 45) # Sets a random width for the leaf.
                height = random.randint(15, 25) # Sets a random height for the leaf.
                x = random.randint(width//2, self.width - width//2) # Random x-coordinate for the leaf's center.
                y = random.randint(height//2, self.height - height//2) # Random y-coordinate for the leaf's center.
                size = max(width, height) # The effective 'size' for collision checks is the larger dimension.
            
            # Check if too close to anthill
            dist_to_anthill = math.sqrt((x - self.anthill_pos[0])**2 + (y - self.anthill_pos[1])**2) # Calculates distance to anthill.
            if dist_to_anthill < 80:  # If the obstacle is too close to the anthill...
                attempts += 1 # ...increment attempts and try again.
                continue
            
            # Check collision with existing obstacles
            too_close = False # Flag to track if the new obstacle overlaps with an existing one.
            for obs in self.obstacles: # Iterate through all previously placed obstacles.
                dist = math.sqrt((x - obs['x'])**2 + (y - obs['y'])**2) # Calculate distance to another obstacle.
                if dist < (size + obs['size']) * 0.8:  # If they are too close (allowing some overlap)...
                    too_close = True # ...set the flag...
                    break # ...and stop checking.
            
            if not too_close: # If a valid position was found (not too close to anything)...
                obstacle = { # ...create a dictionary to store the obstacle's properties.
                    'type': obstacle_type, # The type of obstacle ('stone' or 'leaf').
                    'x': x, 'y': y, # The center coordinates.
                    'size': size, # The radius or max dimension for collision checks.
                    'width': width, # The width of the object.
                    'height': height # The height of the object.
                }
                self.obstacles.append(obstacle) # Add the new obstacle to the list.
                break # Exit the while loop since placement was successful.
            
            attempts += 1 # Increment attempts if placement failed, and try again.

    def place_random_food(self): # Defines a method to place a single food source in a valid random location.
        attempts = 0 # Counter for placement attempts.
        max_attempts = 50 # The maximum number of times to try placing food before giving up.
        
        while attempts < max_attempts: # Loop to find a valid position.
            size = random.randint(6, 13) # Sets a random size (radius) for the food.
            x = random.randint(size, self.width - size) # Random x-coordinate.
            y = random.randint(size, self.height - size) # Random y-coordinate.
            
            # Check distance from anthill (not too close, not too far)
            dist_to_anthill = math.sqrt((x - self.anthill_pos[0])**2 + (y - self.anthill_pos[1])**2) # Calculates distance to anthill.
            if dist_to_anthill < 150 or dist_to_anthill > 900: # If food is outside the desired range...
                attempts += 1 # ...try again.
                continue
            
            # Check collision with obstacles and other food
            valid_position = True # Flag to track if the position is clear.
            
            for obs in self.obstacles: # Iterate through all obstacles.
                dist = math.sqrt((x - obs['x'])**2 + (y - obs['y'])**2) # Calculate distance to an obstacle.
                if dist < size + obs['size'] + 10: # If food is too close to an obstacle...
                    valid_position = False # ...mark position as invalid...
                    break # ...and stop checking.
            
            if not valid_position: # If it failed the obstacle check, restart the while loop.
                attempts += 1
                continue

            for food in self.food_sources: # Iterate through all other food sources.
                dist = math.sqrt((x - food['x'])**2 + (y - food['y'])**2) # Calculate distance to other food.
                if dist < size + food['size'] + 20: # If food is too close to another food source...
                    valid_position = False # ...mark position as invalid...
                    break # ...and stop checking.
            
            if valid_position: # If the position is valid...
                food = { # ...create a dictionary for the new food source.
                    'x': x, 'y': y, # The coordinates.
                    'size': size, # The current size (radius), which can shrink.
                    'initial_size': size, # The original size, for reference.
                    'collected': False, # Flag to track if the food source is depleted.
                    'bites_left': random.randint(10, 30) # How many times an ant can take food from this source.
                }
                self.food_sources.append(food) # Add the new food source to the list.
                break # Exit the while loop.
            
            attempts += 1 # Increment attempts and try again if placement failed.

    def check_collision_with_obstacles(self, x, y, radius): # Defines a method to check if a point collides with any obstacle.
        """Check if a circular object collides with any obstacle"""
        for obstacle in self.obstacles: # Iterate through all obstacles.
            if obstacle['type'] == 'stone': # If the obstacle is a stone...
                # Circular collision for stones
                dist = math.sqrt((x - obstacle['x'])**2 + (y - obstacle['y'])**2) # Calculate distance from point to stone's center.
                if dist < radius + obstacle['size']: # Check for overlap between the two circles.
                    return True # Return True if they collide.
            else:  # If the obstacle is a leaf (treated as a rectangle)...
                # Simple rectangular collision detection
                left = obstacle['x'] - obstacle['width'] // 2 # The left edge of the leaf.
                right = obstacle['x'] + obstacle['width'] // 2 # The right edge of the leaf.
                top = obstacle['y'] - obstacle['height'] // 2 # The top edge of the leaf.
                bottom = obstacle['y'] + obstacle['height'] // 2 # The bottom edge of the leaf.
                
                # Check if circle intersects with rectangle
                closest_x = max(left, min(x, right)) # Find the x-coordinate on the rectangle closest to the circle's center.
                closest_y = max(top, min(y, bottom)) # Find the y-coordinate on the rectangle closest to the circle's center.
                
                dist = math.sqrt((x - closest_x)**2 + (y - closest_y)**2) # Calculate the distance from the circle's center to this closest point.
                if dist < radius: # If the distance is less than the circle's radius, they are colliding.
                    return True # Return True if they collide.
        
        return False # Return False if no collisions were detected after checking all obstacles.

    def find_nearest_food(self, x, y): # Defines a method to find the closest food source to a given point.
        """Find the nearest uncollected food source"""
        nearest_food = None # Variable to store the closest food object found so far.
        min_distance = float('inf') # Variable to store the smallest distance found so far, initialized to infinity.
        
        for food in self.food_sources: # Iterate through all food sources.
            if not food['collected']: # Only consider food that has not been fully collected.
                dist = math.sqrt((x - food['x'])**2 + (y - food['y'])**2) # Calculate the distance to the food.
                if dist < min_distance: # If this food is closer than the previous closest one...
                    min_distance = dist # ...update the minimum distance.
                    nearest_food = food # ...and update the nearest food object.
        
        return nearest_food # Return the closest food object found (or None if no food is available).

    def collect_food(self, x, y, radius): # Defines a method for an ant to take a "bite" from a food source.
        for food in self.food_sources: # Iterate through all food sources.
            # Check if the food is still available and the ant is close enough
            if not food['collected'] and math.hypot(x - food['x'], y - food['y']) < radius + food['size']: # Check for proximity and availability.
                
                # Take one bite
                food['bites_left'] -= 1 # Decrement the number of bites remaining.
                
                # Shrink the food slightly (ensure it doesn't get too small)
                food['size'] = max(2, food['size'] - 0.75) # Reduce the visual size of the food, with a minimum size of 2.
                
                # If no bites are left, the food is fully collected
                if food['bites_left'] <= 0: # Check if the food source is now empty.
                    food['collected'] = True # Mark it as collected.
                
                # Return True to signal the ant got food successfully
                return True # Indicate that a bite was taken.
                
        # Return False if no food was collected
        return False # Indicate that no food was close enough to be collected.

    def draw(self, screen): # Defines the method to draw all environmental objects on the screen.
        # Draw anthill
        pygame.draw.circle(screen, self.ANTHILL_COLOR, self.anthill_pos, 25) # Draws the base of the anthill.
        pygame.draw.circle(screen, (101, 67, 33), self.anthill_pos, 20) # Draws a smaller, darker circle for depth.
        pygame.draw.circle(screen, (60, 30, 15), self.anthill_pos, 10) # Draws the small, dark entrance.
        
        # Draw obstacles
        for obstacle in self.obstacles: # Iterate through all obstacles.
            if obstacle['type'] == 'stone': # If it's a stone...
                pygame.draw.circle(screen, self.STONE_COLOR, # Draw the main body of the stone.
                                   (int(obstacle['x']), int(obstacle['y'])), 
                                   obstacle['size'])
                # Add some texture to stones
                pygame.draw.circle(screen, (100, 100, 100), # Draw an outline for texture/detail.
                                   (int(obstacle['x']), int(obstacle['y'])), 
                                   obstacle['size'], 3)
            else:  # If it's a leaf...
                # Draw leaf as rotated ellipse
                leaf_rect = pygame.Rect(obstacle['x'] - obstacle['width']//2, # Define the rectangle that bounds the ellipse.
                                        obstacle['y'] - obstacle['height']//2,
                                        obstacle['width'], obstacle['height'])
                pygame.draw.ellipse(screen, self.LEAF_COLOR, leaf_rect) # Draw the leaf as an ellipse within that rectangle.
                # Add leaf stem
                stem_start = (obstacle['x'], obstacle['y'] + obstacle['height']//2) # The base of the stem.
                stem_end = (obstacle['x'], obstacle['y'] + obstacle['height']//2 + 8) # The end of the stem.
                pygame.draw.line(screen, (0, 100, 0), stem_start, stem_end, 2) # Draw a short line for the stem.
        
        # Draw food sources
        for food in self.food_sources: # Iterate through all food sources.
            if not food['collected']: # Only draw food that hasn't been depleted.
                # Draw food as orange circles with some detail
                pygame.draw.circle(screen, self.FOOD_COLOR, # Draw the main body of the food.
                                   (int(food['x']), int(food['y'])), 
                                   food['size'])
                pygame.draw.circle(screen, (255, 140, 0), # Draw a slightly smaller, darker circle for detail.
                                   (int(food['x']), int(food['y'])), 
                                   food['size'] - 2)
                # Add small highlight
                highlight_pos = (int(food['x'] - food['size']//3), # Calculate the position for a highlight.
                                 int(food['y'] - food['size']//3))
                pygame.draw.circle(screen, (255, 200, 100), highlight_pos, food['size']//3) # Draw a small, bright circle as a highlight.