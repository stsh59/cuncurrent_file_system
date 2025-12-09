import socket
import threading
import sys
import os
from datetime import datetime

current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir)
sys.path.insert(0, current_dir)

from common.protocol import (
    encode_message, decode_message, create_response, create_notification,
    CMD_UPLOAD, CMD_DOWNLOAD, CMD_LIST, CMD_MESSAGE, CMD_BROADCAST,
    STATUS_SUCCESS, STATUS_ERROR, STATUS_READY, CHUNK_SIZE
)
from file_handler import FileHandler


class Server:
    
    def __init__(self, host='0.0.0.0', port=5555):
        self.host = host
        self.port = port
        self.server_socket = None
        self.clients = {}
        self.clients_lock = threading.Lock()
        self.file_handler = FileHandler("shared_files")
        self.running = False
    
    def start(self):
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        
        try:
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(5)
            self.running = True
            
            print(f"[SERVER] Server started on {self.host}:{self.port}")
            print(f"[SERVER] Waiting for connections...")
            
            while self.running:
                try:
                    client_socket, address = self.server_socket.accept()
                    print(f"[SERVER] New connection from {address}")
                    
                    client_thread = threading.Thread(
                        target=self.handle_client,
                        args=(client_socket, address)
                    )
                    client_thread.daemon = True
                    client_thread.start()
                    
                except Exception as e:
                    if self.running:
                        print(f"[SERVER] Error accepting connection: {e}")
        
        except Exception as e:
            print(f"[SERVER] Error starting server: {e}")
        finally:
            self.shutdown()
    
    def handle_client(self, client_socket, address):
        username = None
        
        try:
            handshake = decode_message(client_socket)
            if not handshake or 'username' not in handshake:
                print(f"[SERVER] Invalid handshake from {address}")
                client_socket.close()
                return
            
            username = handshake['username']
            
            with self.clients_lock:
                if username in self.clients:
                    response = create_response(
                        STATUS_ERROR,
                        "Username already taken"
                    )
                    client_socket.send(encode_message(response))
                    client_socket.close()
                    return
                
                self.clients[username] = client_socket
            
            response = create_response(
                STATUS_SUCCESS,
                f"Welcome {username}!"
            )
            client_socket.send(encode_message(response))
            
            print(f"[SERVER] User '{username}' connected from {address}")
            
            self.broadcast_notification(
                "user_join",
                f"{username} joined the server",
                exclude_user=username
            )
            
            while self.running:
                message = decode_message(client_socket)
                if not message:
                    break
                
                self.route_command(username, message, client_socket)
        
        except Exception as e:
            print(f"[SERVER] Error handling client {username or address}: {e}")
        
        finally:
            if username:
                with self.clients_lock:
                    if username in self.clients:
                        del self.clients[username]
                
                print(f"[SERVER] User '{username}' disconnected")
                
                self.broadcast_notification(
                    "user_leave",
                    f"{username} left the server"
                )
            
            try:
                client_socket.close()
            except:
                pass
    
    def route_command(self, username, message, client_socket):
        command = message.get('command')
        
        try:
            if command == CMD_UPLOAD:
                self.handle_upload(username, message, client_socket)
            elif command == CMD_DOWNLOAD:
                self.handle_download(username, message, client_socket)
            elif command == CMD_LIST:
                self.handle_list(username, client_socket)
            elif command == CMD_MESSAGE:
                self.handle_private_message(username, message)
            elif command == CMD_BROADCAST:
                self.handle_broadcast(username, message)
            else:
                response = create_response(STATUS_ERROR, f"Unknown command: {command}")
                client_socket.send(encode_message(response))
        
        except Exception as e:
            print(f"[SERVER] Error routing command from {username}: {e}")
            response = create_response(STATUS_ERROR, str(e))
            try:
                client_socket.send(encode_message(response))
            except:
                pass
    
    def handle_upload(self, username, message, client_socket):
        filename = message.get('filename')
        filesize = message.get('size')
        
        if not filename or filesize is None:
            response = create_response(STATUS_ERROR, "Invalid upload request")
            client_socket.send(encode_message(response))
            return
        
        print(f"[SERVER] Receiving file '{filename}' ({filesize} bytes) from {username}")
        
        response = create_response(STATUS_READY, "Ready to receive file")
        client_socket.send(encode_message(response))
        
        file_data = b''
        remaining = filesize
        
        while remaining > 0:
            chunk_size = min(CHUNK_SIZE, remaining)
            chunk = client_socket.recv(chunk_size)
            if not chunk:
                break
            file_data += chunk
            remaining -= len(chunk)
        
        success, msg = self.file_handler.upload_file(filename, file_data)
        
        if success:
            response = create_response(STATUS_SUCCESS, msg)
            print(f"[SERVER] File '{filename}' uploaded successfully by {username}")
            
            self.broadcast_notification(
                "file_upload",
                f"{username} uploaded '{filename}'",
                exclude_user=username
            )
        else:
            response = create_response(STATUS_ERROR, msg)
            print(f"[SERVER] File upload failed: {msg}")
        
        client_socket.send(encode_message(response))
    
    def handle_download(self, username, message, client_socket):
        filename = message.get('filename')
        
        if not filename:
            response = create_response(STATUS_ERROR, "Invalid download request")
            client_socket.send(encode_message(response))
            return
        
        print(f"[SERVER] Sending file '{filename}' to {username}")
        
        success, data, filesize = self.file_handler.download_file(filename)
        
        if success:
            response = create_response(
                STATUS_SUCCESS,
                "File found",
                data={"size": filesize}
            )
            client_socket.send(encode_message(response))
            
            offset = 0
            while offset < filesize:
                chunk = data[offset:offset + CHUNK_SIZE]
                client_socket.send(chunk)
                offset += len(chunk)
            
            print(f"[SERVER] File '{filename}' sent to {username}")
        else:
            response = create_response(STATUS_ERROR, data)
            client_socket.send(encode_message(response))
    
    def handle_list(self, username, client_socket):
        success, files = self.file_handler.list_files()
        
        if success:
            response = create_response(
                STATUS_SUCCESS,
                "File list retrieved",
                data={"files": files}
            )
        else:
            response = create_response(STATUS_ERROR, files)
        
        client_socket.send(encode_message(response))
    
    def handle_private_message(self, sender, message):
        recipient = message.get('recipient')
        content = message.get('content')
        
        if not recipient or not content:
            return
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        msg = {
            "type": "message",
            "sender": sender,
            "recipient": recipient,
            "content": content,
            "timestamp": timestamp
        }
        
        with self.clients_lock:
            if recipient in self.clients:
                try:
                    self.clients[recipient].send(encode_message(msg))
                    print(f"[SERVER] Message from {sender} to {recipient}")
                except Exception as e:
                    print(f"[SERVER] Failed to send message to {recipient}: {e}")
            else:
                print(f"[SERVER] User {recipient} not found")
    
    def handle_broadcast(self, sender, message):
        content = message.get('content')
        
        if not content:
            return
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        msg = {
            "type": "broadcast",
            "sender": sender,
            "content": content,
            "timestamp": timestamp
        }
        
        print(f"[SERVER] Broadcast from {sender}: {content}")
        
        with self.clients_lock:
            for username, client_socket in self.clients.items():
                if username != sender:
                    try:
                        client_socket.send(encode_message(msg))
                    except Exception as e:
                        print(f"[SERVER] Failed to broadcast to {username}: {e}")
    
    def broadcast_notification(self, notification_type, content, exclude_user=None):
        notification = create_notification(notification_type, content)
        
        with self.clients_lock:
            for username, client_socket in self.clients.items():
                if username != exclude_user:
                    try:
                        client_socket.send(encode_message(notification))
                    except Exception as e:
                        print(f"[SERVER] Failed to send notification to {username}: {e}")
    
    def shutdown(self):
        print("\n[SERVER] Shutting down...")
        self.running = False
        
        with self.clients_lock:
            for username, client_socket in list(self.clients.items()):
                try:
                    client_socket.close()
                except:
                    pass
            self.clients.clear()
        
        if self.server_socket:
            try:
                self.server_socket.close()
            except:
                pass
        
        print("[SERVER] Server stopped")


def main():
    server = Server(host='0.0.0.0', port=5555)
    
    try:
        server.start()
    except KeyboardInterrupt:
        print("\n[SERVER] Keyboard interrupt received")
        server.shutdown()


if __name__ == "__main__":
    main()

