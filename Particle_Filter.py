import cv2
import numpy as np
import random
from Robot import Robot

class ParticleFilter:
    def __init__(self, map_image_path):
        self.map_image = cv2.imread(map_image_path, cv2.IMREAD_GRAYSCALE)
        if self.map_image is None:
            raise ValueError("Could not load map image")
        self.PIXEL_TO_CM = 1.5
        self.CM_TO_PIXEL = 1.0 / self.PIXEL_TO_CM

    def draw_robot(self, image, robot, color=(0, 255, 0)):
        line_length = 15
        center = (int(robot.x), int(robot.y))

        # use numpy for trig
        end_x = int(robot.x + line_length * np.cos(robot.orientation))
        end_y = int(robot.y + line_length * np.sin(robot.orientation))

        cv2.circle(image, center, 5, color, -1)
        cv2.line(image, center, (end_x, end_y), (0, 0, 255), 2)

    def draw_particles(self, particles, robot):
        image = cv2.cvtColor(self.map_image, cv2.COLOR_GRAY2BGR)

        # draw each particle
        for particle in particles:
            cv2.circle(image, (int(particle.x), int(particle.y)), 2, (0, 255, 0), -1)

        # draw robot
        self.draw_robot(image, robot, (255, 0, 0))

        # draw robot sensor line
        sensor_dist = robot.sense()
        end_x = int(robot.x + sensor_dist * np.cos(robot.orientation))
        end_y = int(robot.y + sensor_dist * np.sin(robot.orientation))
        cv2.line(image, (int(robot.x), int(robot.y)), (end_x, end_y), (0, 255, 255), 1)

        cv2.imshow("Particle Filter", image)
        cv2.waitKey(100)

    def eval(self, r, particles):
        # vectorized distance computation using NumPy
        px = np.array([p.x for p in particles])
        py = np.array([p.y for p in particles])

        dx = px - r.x
        dy = py - r.y

        # numpy sqrt
        distances = np.sqrt(dx*dx + dy*dy)

        return np.mean(distances)

    def normalize_weights(self, w, N):
        """Normalize weights with epsilon to prevent zeros, and return normalized array."""
        epsilon = 1e-10  # Small value to avoid zero weights
        w = np.array(w, dtype=float) + epsilon  # Add epsilon to all weights
        total_w = np.sum(w)
        if total_w > 0:
            w /= total_w
        else:
            w[:] = 1.0 / N
        return w

    def entropy(self, weights):
        """Calculate Shannon entropy of the particle weights to measure uncertainty."""
        epsilon = 1e-10  # Avoid log(0) by ensuring no exact zeros
        weights = np.array(weights, dtype=float) + epsilon
        weights /= np.sum(weights)  # Ensure normalized
        return -np.sum(weights * np.log(weights))  # Natural log for entropy
