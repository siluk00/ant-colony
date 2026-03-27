import pygame # Imports the pygame library for creating games and multimedia applications.
import random # Imports the random library for generating random numbers.
import math # Imports the math library for mathematical functions.
from pheromone import PheromoneGrid # Imports the PheromoneGrid class, though it's already typed in the parameters.

class Ant: # Defines the class for an individual ant, controlling its behavior, movement, and appearance.
    def __init__(self, x, y, scale=0.3, environment=None, pheromone_grid = None): # The constructor for the Ant class.
        self.x = x # The current x-coordinate of the ant's center.
        self.y = y # The current y-coordinate of the ant's center.
        self.pheromone_grid = pheromone_grid # A reference to the shared pheromone grid object.
        self.pheromone_lay_timer = 0 # A timer to control how often pheromones are laid.
        self.start_x, self.start_y = x, y  # Stores the initial position, which is the anthill.
        self.angle = random.uniform(0, 2 * math.pi) # The direction the ant is facing, in radians.
        self.speed = 0.0 # The current speed of the ant.
        self.target_speed = 0.0 # The speed the ant is trying to reach.
        self.leg_phase = 0.0 # A value from 0 to 1 that controls the leg animation cycle.
        self.environment = environment # A reference to the shared environment object (for food, obstacles).
        
        # Size and hitbox
        self.scale = scale # The overall size multiplier for the ant.
        self.detection_radius = 60 * self.scale # The radius within which the ant can detect things (not currently used).
        self.base_width = 48 # The base width of the ant model before scaling.
        self.base_height = 18 # The base height of the ant model before scaling.
        self.width = self.base_width * self.scale # The scaled width of the ant.
        self.height = self.base_height * self.scale # The scaled height of the ant.
        self.hitbox_radius = (self.width + self.height) / 4 # The radius of the simplified circular hitbox for collisions.
        
        # Behavioral states
        self.state = "exploring" # The current behavior state of the ant (e.g., "exploring", "eating").
        self.state_timer = 0 # A timer to track how long the ant has been in its current state.
        self.direction_change_timer = 0 # A timer to control random direction changes while exploring.
        self.food_collected = 0 # A counter for how many pieces of food this ant has brought back.
        self.carrying_food = False # A boolean flag indicating if the ant is currently carrying food.
        self.target_food = None # A reference to a specific food object the ant is targeting (not currently used).
        self.return_to_anthill = False # A flag indicating the ant's goal is to return to the anthill.
        
        # Pathfinding
        self.stuck_timer = 0 # A timer that increments when the ant is not making progress.
        self.avoid_direction = 0 # The direction to move to avoid an obstacle (not currently used).
        self.last_positions = []  # A list to store recent positions to detect if the ant is stuck.
        
        # Movement parameters
        self.max_speed = 2.5 * (1.0 + (self.scale - 1.0) * 0.3) # The top speed of the ant, adjusted by scale.
        self.acceleration = 0.08 # The rate at which the ant speeds up.
        self.deceleration = 0.12 # The rate at which the ant slows down.
        
        # Behavioral timers
        self.exploration_time = random.randint(120, 300) # How long the ant will explore before considering a pause.
        self.pause_time = random.randint(30, 90) # How long the ant will pause for.
        self.eating_time = random.randint(60, 120)  # How long the ant spends at a food source.
        self.direction_change_frequency = random.randint(60, 180) # How often the ant randomly changes direction.

    def update(self, screen_width, screen_height): # The main update method called every frame for each ant.
        self.track_position() # Checks if the ant is stuck.
        self.update_behavior() # Updates the ant's current state and decisions.
        self.update_movement() # Updates the ant's speed.
        self.update_position(screen_width, screen_height) # Updates the ant's x, y coordinates and handles collisions.
        self.update_animation() # Updates the leg animation phase.

    def track_position(self): # Defines a method to monitor movement and detect if the ant is stuck.
        """Track recent positions to detect if ant is stuck"""
        self.last_positions.append((self.x, self.y)) # Adds the current position to the history.
        if len(self.last_positions) > 30:  # Limits the history to the last 30 frames.
            self.last_positions.pop(0) # Removes the oldest position.
        
        # Check if stuck (not moving much in last 30 frames)
        if len(self.last_positions) >= 30: # Only check if we have enough data.
            recent_movement = 0 # Variable to accumulate total distance moved recently.
            for i in range(1, len(self.last_positions)): # Loop through the position history.
                dx = self.last_positions[i][0] - self.last_positions[i-1][0] # Change in x.
                dy = self.last_positions[i][1] - self.last_positions[i-1][1] # Change in y.
                recent_movement += math.sqrt(dx*dx + dy*dy) # Add the distance between frames to the total.
            
            if recent_movement < 20 and self.speed > 0.5:  # If the ant should be moving but hasn't moved far...
                self.stuck_timer += 1 # ...increment the stuck timer.
            else: # Otherwise...
                self.stuck_timer = 0 # ...reset the stuck timer.

    def update_behavior(self): # The "brain" of the ant, controlling state transitions.
        self.state_timer += 1 # Increment the timer for the current state.
        self.direction_change_timer += 1 # Increment the timer for random direction changes.

        # --- Pheromone laying logic (runs every frame) ---
        self.pheromone_lay_timer -= 1 # Decrement the pheromone timer.
        if self.pheromone_grid and self.pheromone_lay_timer <= 0: # If it's time to lay a pheromone...
            if self.state == "returning": # And the ant is returning with food...
                self.pheromone_grid.add_pheromone(self.x, self.y, 'food') # ...lay a "food" pheromone.
            elif self.state == "exploring": # If the ant is exploring...
                self.pheromone_grid.add_pheromone(self.x, self.y, 'home', strength=20) # ...lay a weaker "home" pheromone.
            self.pheromone_lay_timer = 5 # Reset the timer.

        # First, check for immediate goals like finding food
        if self.state == "exploring" and not self.carrying_food: # If exploring and not carrying food...
            if self.environment.collect_food(self.x, self.y, self.hitbox_radius): # ...check if it's on a food source.
                self.state = "eating" # If so, change state to "eating".
                self.state_timer = 0 # Reset the state timer.
                self.target_speed = 0.0 # Stop moving.
                self.carrying_food = True # Set the carrying food flag.
                return # Exit the function to start eating immediately.

        if self.stuck_timer > 30: # If the ant has been stuck for a while...
            self.handle_stuck() # ...run the logic to get unstuck.
            return # Exit the function.

        # If no immediate goals are met, perform current state's main action
        if self.state == "exploring": # If in the "exploring" state...
            self.explore_behavior() # ...run the exploration logic.
        elif self.state == "eating": # If in the "eating" state...
            self.eating_behavior() # ...run the eating logic.
        elif self.state == "returning": # If in the "returning" state...
            self.returning_behavior() # ...run the returning logic.
        elif self.state == "pausing": # If in the "pausing" state...
            self.pausing_behavior() # ...run the pausing logic.
            
    def explore_behavior(self): # Defines the logic for when the ant is exploring for food.
        # --- NEW PHEROMONE FOLLOWING LOGIC ---
        if self.pheromone_grid: # Check if a pheromone grid exists.
            # Define 3 "sensors" to look ahead of the ant
            sniff_dist = 15  # How far ahead to "sniff" in pixels.
            sensors = { # A dictionary defining the three sensor directions relative to the ant's angle.
                'left': self.angle - 0.5,  # about 30 degrees left.
                'ahead': self.angle, # straight ahead.
                'right': self.angle + 0.5  # about 30 degrees right.
            }

            best_angle = self.angle # The direction to turn towards, defaults to straight ahead.
            max_strength = -1 # The strongest pheromone scent found, initialized to -1.

            # Check the pheromone strength at each sensor's position
            for direction, angle in sensors.items(): # Loop through each sensor.
                sniff_x = self.x + sniff_dist * math.cos(angle) # Calculate the x position of the sensor.
                sniff_y = self.y + sniff_dist * math.sin(angle) # Calculate the y position of the sensor.
                strength = self.pheromone_grid.get_strength_at(sniff_x, sniff_y, 'food') # Get the "food" pheromone strength at that point.
                
                if strength > max_strength: # If this sensor detects a stronger trail...
                    max_strength = strength # ...update the max strength.
                    best_angle = angle # ...and set the best angle to this sensor's direction.
            
            # If a significant trail is found, smoothly steer toward the strongest point
            if max_strength > 10: # Check if the found trail is strong enough to follow.
                # Calculate the difference between current angle and best angle
                angle_diff = (best_angle - self.angle + math.pi) % (2 * math.pi) - math.pi # Find the shortest way to turn.
                # Apply a gentle turn
                self.angle += angle_diff * 0.15 # Turn slightly towards the best angle.
                self.target_speed = self.max_speed # Move at full speed.
                return # Prioritize following the trail and exit this function.

        # --- FALLBACK: RANDOM WANDERING (if no strong trail is found) ---
        self.target_speed = self.max_speed * random.uniform(0.7, 1.0) # Set a random target speed.
        if self.direction_change_timer > self.direction_change_frequency: # If it's time to change direction...
            self.angle += random.uniform(-0.5, 0.5) # ...add a random turn.
            self.direction_change_timer = 0 # ...and reset the timer.
            
        self.angle += random.uniform(-0.03, 0.03) # Add a slight, constant "wiggle" to the movement.
        
        if self.state_timer > self.exploration_time and random.random() < 0.3: # After exploring for a while, there's a chance to pause.
            self.state = "pausing" # Change state to "pausing".
            self.state_timer = 0 # Reset the state timer.

    def eating_behavior(self): # Defines the logic for when the ant is at a food source.
        self.target_speed = 0.0 # The ant stops moving.
        
        if self.state_timer > self.eating_time: # If the ant has spent enough time eating...
            self.food_collected += 1 # ...increment its personal food counter.
            self.state = "returning" # ...change state to "returning".
            self.state_timer = 0 # ...reset the state timer.
            self.return_to_anthill = True # ...set the goal to return home.

    def returning_behavior(self): # Defines the logic for returning to the anthill.
        if not self.environment: # Safety check for the environment object.
            return
        
        # Head back to anthill
        anthill_pos = self.environment.anthill_pos # Get the anthill's coordinates.
        anthill_angle = math.atan2(anthill_pos[1] - self.y, anthill_pos[0] - self.x) # Calculate the angle from the ant to the anthill.
        angle_diff = anthill_angle - self.angle # Find the difference to the current angle.
        
        # Normalize angle difference to find the shortest turn
        while angle_diff > math.pi: angle_diff -= 2 * math.pi
        while angle_diff < -math.pi: angle_diff += 2 * math.pi
        
        # Turn towards anthill
        self.angle += angle_diff * 0.08 # Smoothly turn towards the anthill.
        self.target_speed = self.max_speed * 1.2  # Move faster when returning home.
        
        # Check if reached anthill
        dist_to_anthill = math.sqrt((self.x - anthill_pos[0])**2 + (self.y - anthill_pos[1])**2) # Calculate distance to anthill.
        if dist_to_anthill < 30: # If the ant is close enough to the anthill...
            self.carrying_food = False # ...it drops off the food.
            self.return_to_anthill = False # ...its goal is no longer to return.
            self.state = "pausing" # ...it changes state to "pausing".
            self.state_timer = 0 # ...resets the state timer.
            self.pause_time = random.randint(60, 120)  # It takes a longer pause after a successful trip.

    def pausing_behavior(self): # Defines the logic for when the ant is resting.
        self.target_speed = 0.0 # The ant stops moving.
        
        if random.random() < 0.02: # Occasionally, it might twitch its antennae or turn slightly.
            self.angle += random.uniform(-0.1, 0.1)
        
        if self.state_timer > self.pause_time: # If the pause time is over...
            self.state = "exploring" # ...it goes back to exploring.
            self.state_timer = 0 # ...resets the state timer.
            self.exploration_time = random.randint(120, 300) # ...and sets a new exploration duration.

    def handle_stuck(self): # Defines the logic to get the ant unstuck from an obstacle.
        """Handle ant being stuck behind obstacle"""
        self.angle += random.uniform(math.pi/3, 2*math.pi/3)  # Makes a significant, random turn.
        self.stuck_timer = 0 # Resets the stuck timer.
        self.last_positions = []  # Clears the position history to restart stuck detection.

    def update_movement(self): # Updates the ant's current speed to match its target speed smoothly.
        speed_diff = self.target_speed - self.speed # Calculate the difference between target and current speed.
        
        if speed_diff > 0: # If the ant needs to speed up...
            self.speed += self.acceleration # ...increase speed by the acceleration amount.
            self.speed = min(self.speed, self.target_speed) # ...but don't exceed the target speed.
        elif speed_diff < 0: # If the ant needs to slow down...
            self.speed -= self.deceleration # ...decrease speed by the deceleration amount.
            self.speed = max(self.speed, self.target_speed) # ...but don't go below the target speed.

    def update_position(self, screen_width, screen_height): # Calculates the next position and handles collisions.
        # Calculate next position
        next_x = self.x + self.speed * math.cos(self.angle) # The potential next x-coordinate.
        next_y = self.y + self.speed * math.sin(self.angle) # The potential next y-coordinate.
        
        # Check for obstacle collision
        if self.environment and self.environment.check_collision_with_obstacles(next_x, next_y, self.hitbox_radius): # If the next move would cause a collision...
            # Try to go around obstacle by testing a few angles
            for turn_angle in [math.pi/3, -math.pi/3, math.pi/2, -math.pi/2]: # List of angles to try.
                test_angle = self.angle + turn_angle # Create a new potential angle.
                test_x = self.x + self.speed * math.cos(test_angle) # Calculate the test x position.
                test_y = self.y + self.speed * math.sin(test_angle) # Calculate the test y position.
                
                if not self.environment.check_collision_with_obstacles(test_x, test_y, self.hitbox_radius): # If this new direction is clear...
                    self.angle = test_angle # ...adopt the new angle.
                    next_x, next_y = test_x, test_y # ...update the next position.
                    break # ...and stop checking other angles.
            else: # If all attempted turns are also blocked...
                # If all directions blocked, stop and turn around
                self.target_speed = 0.0 # ...stop moving.
                self.angle += math.pi + random.uniform(-0.3, 0.3) # ...turn around.
                return # Exit the function for this frame.
        
        # Update position if no collision or after finding a clear path
        self.x, self.y = next_x, next_y
        
        # Boundary behavior to keep the ant on screen
        margin = 10 # A small margin from the screen edges.
        
        if self.x < margin: # If it hits the left wall...
            self.angle = random.uniform(-math.pi/3, math.pi/3) # ...turn to the right.
            self.x = margin # ...and move it back inside the margin.
        elif self.x > screen_width - margin: # If it hits the right wall...
            self.angle = random.uniform(2*math.pi/3, 4*math.pi/3) # ...turn to the left.
            self.x = screen_width - margin # ...and move it back inside.
            
        if self.y < margin: # If it hits the top wall...
            self.angle = random.uniform(math.pi/6, 5*math.pi/6) # ...turn downwards.
            self.y = margin # ...and move it back inside.
        elif self.y > screen_height - margin: # If it hits the bottom wall...
            self.angle = random.uniform(7*math.pi/6, 11*math.pi/6) # ...turn upwards.
            self.y = screen_height - margin # ...and move it back inside.

    def update_animation(self): # Updates the phase of the leg-walking animation.
        if self.speed > 0.1: # Only animate if the ant is moving.
            self.leg_phase = (self.leg_phase + self.speed * 0.06) % 1.0 # Increment phase based on speed, looping at 1.0.

    def get_hitbox_circle(self): # A helper method to get the ant's collision circle.
        return (self.x, self.y), self.hitbox_radius # Returns the center and radius.

    def check_collision_with_point(self, point_x, point_y): # Checks if a point is inside the ant's hitbox.
        dx = self.x - point_x # Difference in x.
        dy = self.y - point_y # Difference in y.
        distance = math.sqrt(dx * dx + dy * dy) # Calculate distance.
        return distance <= self.hitbox_radius # Return True if the distance is less than the radius.

    def draw(self, screen, brown_color, body_color, black_color, show_hitbox=False): # The main drawing method.
        # Calculate positions of body segments based on angle and scale
        body_offsets = [20 * self.scale, 8 * self.scale, 0, -8 * self.scale, -24 * self.scale] # Distances of segments from center.
        head_pos = (self.x + body_offsets[0] * math.cos(self.angle), self.y + body_offsets[0] * math.sin(self.angle))
        prothorax_pos = (self.x + body_offsets[1] * math.cos(self.angle), self.y + body_offsets[1] * math.sin(self.angle))
        mesothorax_pos = (self.x, self.y) # The center of the ant is the mesothorax.
        metathorax_pos = (self.x + body_offsets[3] * math.cos(self.angle), self.y + body_offsets[3] * math.sin(self.angle))
        abdomen_pos = (self.x + body_offsets[4] * math.cos(self.angle), self.y + body_offsets[4] * math.sin(self.angle))
        leg_attachments = [prothorax_pos, mesothorax_pos, metathorax_pos] # Points where legs connect to the body.

        # Draw body parts by calling a helper function
        self.draw_body(screen, body_color, black_color, abdomen_pos, head_pos, prothorax_pos, mesothorax_pos, metathorax_pos)
        
        # Draw legs by calling a helper function
        self.draw_legs(screen, brown_color, leg_attachments)
        
        # Draw antennae by calling a helper function
        self.draw_antennae(screen, brown_color, head_pos)
        
        # Draw food indicator when carrying
        if self.carrying_food: # If the ant is carrying food...
            food_pos = (head_pos[0] + 10 * self.scale * math.cos(self.angle), head_pos[1] + 10 * self.scale * math.sin(self.angle)) # Position in front of the head.
            pygame.draw.circle(screen, (255, 165, 0), food_pos, int(4 * self.scale)) # ...draw a small orange circle.
        
        # Draw hitbox for debugging
        if show_hitbox: # If hitbox visibility is turned on...
            pygame.draw.circle(screen, (255, 0, 0), (int(self.x), int(self.y)), int(self.hitbox_radius), 2) # ...draw a red circle representing the hitbox.

    def draw_body(self, screen, body_color, black_color, abdomen_pos, head_pos, prothorax_pos, mesothorax_pos, metathorax_pos): # Draws the segments of the ant's body.
        abdomen_width = int(24 * self.scale) # Scaled width of the abdomen.
        abdomen_height = int(18 * self.scale) # Scaled height of the abdomen.
        pygame.draw.ellipse(screen, body_color, (abdomen_pos[0] - abdomen_width//2, abdomen_pos[1] - abdomen_height//2, abdomen_width, abdomen_height))
        
        # Draw the three parts of the thorax as circles
        pygame.draw.circle(screen, body_color, (int(metathorax_pos[0]), int(metathorax_pos[1])), int(6 * self.scale))
        pygame.draw.circle(screen, body_color, (int(mesothorax_pos[0]), int(mesothorax_pos[1])), int(7 * self.scale))
        pygame.draw.circle(screen, body_color, (int(prothorax_pos[0]), int(prothorax_pos[1])), int(6 * self.scale))
        
        # Draw the head
        head_width = int(12 * self.scale) # Scaled width of the head.
        head_height = int(10 * self.scale) # Scaled height of the head.
        pygame.draw.ellipse(screen, black_color, (head_pos[0] - head_width//2, head_pos[1] - head_height//2, head_width, head_height))

    def draw_legs(self, screen, brown_color, leg_attachments): # Draws the ant's six legs with a walking animation.
        leg_base_angles = [math.pi/2.5, -math.pi/2.5, math.pi/6, -math.pi/6, math.pi/2.5, -math.pi/2.5] # The resting angle of each leg.
        tripod_one = [0, 3, 4] # The indices of the legs in the first tripod group (front-left, middle-right, back-left).
        cycle_progress = self.leg_phase # The current point in the animation cycle (0 to 1).
        is_tripod_one_swinging = cycle_progress < 0.5 # The first tripod swings for the first half of the cycle.
        normalized_progress = (cycle_progress % 0.5) * 2 # A value from 0 to 1 representing progress within the current swing/stance phase.

        for i in range(6): # Loop through each of the six legs.
            # Determine if the current leg is in its "swing" phase (moving through the air)
            is_swinging = (i in tripod_one and is_tripod_one_swinging) or (i not in tripod_one and not is_tripod_one_swinging)
            
            max_sweep = math.pi / 4 # The maximum angle a leg sweeps forward or backward.
            
            if is_swinging and self.speed > 0.1: # If the leg is swinging forward...
                swing_arc = math.sin(normalized_progress * math.pi) # Use a sine wave for smooth acceleration/deceleration.
                leg_angle_offset = max_sweep * (1 - swing_arc) # Calculate the angle offset.
            elif self.speed > 0.1: # If the leg is in its "stance" phase (on the ground, pushing backward)...
                leg_angle_offset = -max_sweep + max_sweep * normalized_progress * 2 # Move it linearly from front to back.
            else: # If the ant is not moving...
                leg_angle_offset = 0 # ...there is no offset.

            leg_angle = self.angle + leg_base_angles[i] + leg_angle_offset # The final angle of the first leg segment.
            attach_point = leg_attachments[i // 2] # The point on the thorax where the leg connects.

            femur_length = 15 * self.scale # Length of the upper leg segment.
            tibia_length = 15 * self.scale # Length of the lower leg segment.
            knee_bend = math.pi / 4 # The angle of the knee joint.

            # Calculate the position of the "knee"
            knee_x = attach_point[0] + femur_length * math.cos(leg_angle)
            knee_y = attach_point[1] + femur_length * math.sin(leg_angle)
            
            # Calculate the position of the "foot"
            foot_x = knee_x + tibia_length * math.cos(leg_angle + knee_bend * (-1 if i % 2 == 0 else 1))
            foot_y = knee_y + tibia_length * math.sin(leg_angle + knee_bend * (-1 if i % 2 == 0 else 1))

            leg_thickness = max(1, int(2 * self.scale)) # The thickness of the leg lines.
            pygame.draw.line(screen, brown_color, attach_point, (knee_x, knee_y), leg_thickness) # Draw the upper leg.
            pygame.draw.line(screen, brown_color, (knee_x, knee_y), (foot_x, foot_y), leg_thickness) # Draw the lower leg.

    def draw_antennae(self, screen, brown_color, head_pos): # Draws the two wiggling antennae.
        for i in [-1, 1]: # Loop for the left (-1) and right (1) antenna.
            wiggle_intensity = 0.4 if self.state == "exploring" else 0.1 # Antennae wiggle more when exploring.
            wiggle = wiggle_intensity * math.sin(self.leg_phase * 8 + i) # Use a sine wave for the wiggle animation.
            
            antenna_base_angle = self.angle + i * (math.pi / 4) # The base angle of the antenna.
            antenna_length = 10 * self.scale # The length of each antenna segment.
            
            # Calculate the midpoint of the antenna
            mid_x = head_pos[0] + antenna_length * math.cos(antenna_base_angle + wiggle)
            mid_y = head_pos[1] + antenna_length * math.sin(antenna_base_angle + wiggle)
            
            # Calculate the endpoint of the antenna
            end_x = mid_x + antenna_length * math.cos(antenna_base_angle - wiggle * 0.5)
            end_y = mid_y + antenna_length * math.sin(antenna_base_angle - wiggle * 0.5)
            
            antenna_thickness = max(1, int(1 * self.scale)) # Thickness of the antenna line.
            pygame.draw.lines(screen, brown_color, False, [head_pos, (mid_x, mid_y), (end_x, end_y)], antenna_thickness) # Draw the two segments of the antenna.