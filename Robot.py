import cv2
import numpy as np
import random
from math import *

class Robot:
    def __init__(self, map_image=None):
        self.map_image = map_image
        if map_image is not None:
            self.world_height = map_image.shape[0]
            self.world_width = map_image.shape[1]
        else:
            self.world_height = 0
            self.world_width = 0
        self.FREE_SPACE_THRESHOLD = 200

        # Initialize in random free space if map_image is provided
        self.x = 0
        self.y = 0
        self.orientation = random.random() * 2.0 * pi
        self.forward_noise = 3.0
        self.turn_noise = 0.15
        self.sense_noise = 5.0

        if map_image is not None:
            max_attempts = 1000
            for _ in range(max_attempts):
                test_x = random.random() * self.world_width
                test_y = random.random() * self.world_height
                if self.is_free_space(test_x, test_y):
                    self.x = test_x
                    self.y = test_y
                    break

    def is_free_space(self, x, y):
        if self.map_image is None:
            return False
        if 0 <= x < self.world_width and 0 <= y < self.world_height:
            return self.map_image[int(y), int(x)] > self.FREE_SPACE_THRESHOLD
        return False

    def cast_ray(self, x, y, orientation, max_distance=500):
        if self.map_image is None:
            return max_distance

        step = 1.0
        distance = 0.0

        while distance < max_distance:
            check_x = x + distance * cos(orientation)
            check_y = y + distance * sin(orientation)

            if not (0 <= check_x < self.world_width and 0 <= check_y < self.world_height):
                return max_distance

            if self.map_image[int(check_y), int(check_x)] <= self.FREE_SPACE_THRESHOLD:
                return distance

            distance += step

        return max_distance

    def set(self, new_x, new_y, new_orientation):
        if self.map_image is None:
            raise ValueError('Map image not set')

        if not (0 <= new_x < self.world_width):
            raise ValueError('X coordinate out of bound')
        if not (0 <= new_y < self.world_height):
            raise ValueError('Y coordinate out of bound')
        if not self.is_free_space(new_x, new_y):
            raise ValueError('Position is in occupied space')
        if not (0 <= new_orientation < 2 * pi):
            raise ValueError('Orientation must be in [0..2pi]')
        self.x = float(new_x)
        self.y = float(new_y)
        self.orientation = float(new_orientation)

    def set_noise(self, new_f_noise, new_t_noise, new_s_noise):
        self.forward_noise = float(new_f_noise)
        self.turn_noise = float(new_t_noise)
        self.sense_noise = float(new_s_noise)

    def sense(self):
        """Sense distance to obstacle in front of robot"""
        if self.map_image is None:
            return 0
        distance = self.cast_ray(self.x, self.y, self.orientation)
        distance += random.gauss(0.0, self.sense_noise)
        return max(0, distance)

    def move(self, turn, forward):
        if forward < 0:
            raise ValueError('Robot cannot move backwards')

        orientation = self.orientation + float(turn) + random.gauss(0.0, self.turn_noise)
        orientation %= 2 * pi

        dist = float(forward) + random.gauss(0.0, self.forward_noise)

        new_x = self.x + (cos(orientation) * dist)
        new_y = self.y + (sin(orientation) * dist)

        if not (0 <= new_x < self.world_width and 0 <= new_y < self.world_height):
            return self

        if not self.is_free_space(new_x, new_y):
            return self

        res = Robot(self.map_image)
        res.set(new_x, new_y, orientation)
        res.set_noise(self.forward_noise, self.turn_noise, self.sense_noise)
        return res

    def Gaussian(self, mu, sigma, x):
        return exp(-((mu - x) ** 2) / (sigma ** 2) / 2.0) / sqrt(2.0 * pi * (sigma ** 2))

    def measurement_prob(self, measurement):
        if self.map_image is None:
            return 0
        expected_dist = self.cast_ray(self.x, self.y, self.orientation)
        # Use a reasonable fraction of the measurement as noise
        effective_noise = 0.1 * max(measurement, 100)  # 10% of the measurement or 100 pixels, whichever is larger
        prob = self.Gaussian(expected_dist, effective_noise, measurement)
        return prob


    def __repr__(self):
        return f'[x={self.x:.2f} y={self.y:.2f} orient={self.orientation:.2f}]'
    

