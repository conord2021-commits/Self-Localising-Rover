import cv2
import numpy as np
import random
import math  
import time  

from JSON_Client import WaveshareRover  
from UDP_Client import UDP_Client
from Particle_Filter import ParticleFilter
from Robot import Robot

class rover_Controller:
    def __init__(self, json_client, udp_client, particle_filter):
        self.rover = json_client
        self.arduino = udp_client
        self.particle_filter = particle_filter
        self.cm_pixel = particle_filter.CM_TO_PIXEL  
        
        # Initialise particle filter, create weights, etc
        self.N = 2000  # Number of particles (adjust as needed)
        self.particles = []
        
        for i in range(self.N):
            p = Robot(self.particle_filter.map_image)
            p.set_noise(1 * self.cm_pixel, 0.15, 3.0 * self.cm_pixel)
            self.particles.append(p)
            
        self.w = np.ones(self.N) / self.N  # Initial uniform weights
        self.entropy_threshold = 0.35  # Threshold for low entropy (tune this)
        self.current_entropy = float('inf')  # Initialize entropy (starts high)
        
    def get_real_distance(self):
        try:
            dist_cm_str = self.arduino.get_dist()
            dist_cm = float(dist_cm_str)
            return dist_cm * self.cm_pixel  # Use self.cm_pixel instead of pf.CM_TO_PIXEL
        except (ValueError, TypeError) as e:
            print(f"Error parsing distance: {e}. Using default 0.")
            return 0.0
    
    def move_forward(self):
        # Physical move
        self.rover.move(0.2, 1)  # 30cm forward
        
        # Also move particles
        MOVE_DISTANCE_PIXELS = 30.0 * self.cm_pixel  # 30cm in pixels
        self.particles = [p.move(0.0, MOVE_DISTANCE_PIXELS) for p in self.particles]  # Move particles forward (no turn)
        
        # Update weights and resample after movement
        self._update_filter()
    
    def turn_left(self):
        # Physical turn
        #self.rover.turn(0.5, 0.5)  # 90 degrees left
        self.rover.turn_left()  # 45 degrees left, more consistent
        
        # Also turn particles
        TURN_ANGLE = math.pi / 4  # 45 degrees in radians
        self.particles = [p.move(TURN_ANGLE, 0.0) for p in self.particles]  # Turn particles left (no forward move)
        
        # Update weights and resample after turn
        self._update_filter()
    
    def turn_right(self):
        # Physical turn
        #self.rover.turn(0.5, -0.5)  # 90 degrees right
        self.rover.turn_right()  # 45 degrees right, more consistent
        
        # Also turn particles
        TURN_ANGLE = -math.pi / 4  # -45 degrees in radians
        self.particles = [p.move(TURN_ANGLE, 0.0) for p in self.particles]  # Turn particles right (no forward move)
        
        # Update weights and resample after turn
        self._update_filter()
    
    def _update_filter(self):
        Z_real = self.get_real_distance()
        w_raw = np.array([p.measurement_prob(Z_real) for p in self.particles], dtype=float)
        self.w = self.particle_filter.normalize_weights(w_raw, self.N)
        
        # Resample
        p3 = []
        index = int(random.random() * self.N)
        beta = 0.0
        mw = np.max(self.w) if np.max(self.w) > 0 else 1.0
        for i in range(self.N):
            beta += random.random() * 1.0 * mw
            while beta > self.w[index]:
                beta -= self.w[index]
                index = (index + 1) % self.N
            p3.append(self.particles[index])
        self.particles = p3
        
        # Recalculate entropy using the existing method in ParticleFilter
        self.current_entropy = self.particle_filter.entropy(self.w)

if __name__ == "__main__":
    # Initialize components
    pf = ParticleFilter(r"C:\Users\U\Desktop\Autonomous systems project\Mapping_Stuff\filledmap.png")
    rover = rover_Controller(
        WaveshareRover("192.168.4.1"),
        UDP_Client('192.168.4.14', 5000),
        pf
    )
    
    print("Rover connected. Starting localization...")
    
    cv2.namedWindow("Particle Filter")

    max_rotations = 20      # Safety limit
    rotation_count = 0

    while rotation_count < max_rotations and rover.current_entropy > rover.entropy_threshold:
        
        print(f"\nRotation {rotation_count + 1}: Entropy = {rover.current_entropy:.4f}")

        # --------- Turn Left Random Times  ---------
        num_turns_left = random.randint(1, 3)
        for _ in range(num_turns_left):
            rover.turn_left()
            print("Turned left.")
            rotation_count += 1

            if rotation_count >= max_rotations or rover.current_entropy <= rover.entropy_threshold:
                print("Entropy threshold reached")
                break
        if rotation_count >= max_rotations or rover.current_entropy <= rover.entropy_threshold:
            print("Entropy threshold reached")
            break

        num_turns_right = random.randint(1, 3)
        for _ in range(num_turns_right):
            rover.turn_right()
            print("Turned right.")
            rotation_count += 1

            if rotation_count >= max_rotations or rover.current_entropy <= rover.entropy_threshold:
                print("Entropy threshold reached")
                break

        max_idx = np.argmax(rover.w)
        pf.draw_particles(rover.particles, rover.particles[max_idx])
        time.sleep(2)

    cv2.waitKey(0)
    cv2.destroyAllWindows()


