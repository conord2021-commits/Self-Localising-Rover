import socket

class UDP_Client:
    def __init__(self, ip_address, port):
        self.ip = ip_address
        self.port = port
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        
    def get_sensor_val(self, msg):
        self.socket.sendto(msg.encode(), (self.ip, self.port))
        print(f"Sent: {msg}")

        self.socket.settimeout(2)
        
        try:
            response, addr = self.socket.recvfrom(1024)
            print(f"Received from {addr}: {response.decode()}")
            return response.decode()
            
        except socket.timeout:
            print("No response (timeout)")
            return None
        
    def get_dist(self):
        return self.get_sensor_val("dist")
        
    def close(self):
        self.socket.close()
        print("Socket Closed")

if __name__ == "__main__":
    client = UDP_Client('192.168.4.14', 5000)
    dist = client.get_dist()
    print(f"Distance: {dist}")
    client.close()
