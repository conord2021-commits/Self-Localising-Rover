import requests
import time
import json
import math


class WaveshareRover:

    def __init__(self, ip_address):
        self.ip = ip_address
        self.base_url = f"http://{ip_address}/js?json="
        print(f"Waveshare Rover initialized at {ip_address}")
    
    def _send_command(self, command_dict):
        """Send a JSON command to the rover."""
        try:
            json_cmd = json.dumps(command_dict)
            url = self.base_url + json_cmd
            response = requests.get(url, timeout=2)
            return response.text
        except requests.exceptions.RequestException as e:
            return f"Error: {e}"
    
    def move(self, speed, seconds):
        # Speed from 0 to 0.5
        cmd = {"T": 1, "L": speed, "R": speed}
        self._send_command(cmd)
        time.sleep(seconds)
        return self.stop()
    
    def turn_left(self):

        left_speed  = -0.25
        right_speed = 0.25

        cmd = {"T": 1, "L": left_speed, "R": right_speed}
        self._send_command(cmd)
        time.sleep(0.5)
        return self.stop()

    def turn_right(self):

        left_speed  = 0.25
        right_speed = -0.25
        
        print("executing move")
        cmd = {"T": 1, "L": left_speed, "R": right_speed}
        self._send_command(cmd)
        time.sleep(0.5)
        return self.stop()        

    def stop(self):
        cmd = {"T": 1, "L": 0, "R": 0}
        return self._send_command(cmd)
    
    def get_imu(self):
        """Request IMU JSON data."""
        cmd = {"T": 130}
        return self._send_command(cmd)
    

if __name__ == "__main__":
    
    rover = WaveshareRover("192.168.4.1")
    print("\n=== Waveshare Rover Control Demo ===\n")
    
    # Request IMU data
    #imu_raw = rover.get_imu()
    #print("Raw IMU JSON:", imu_raw)
    
    #rover.move(0.2, 1) # 30cm 
  
    rover.turn_left() # 45 degrees
    #rover.turn_right() #45 degrees 
