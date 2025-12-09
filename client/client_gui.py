import socket
import threading
import sys
import os
import queue
import argparse
import time
from tkinter import *
from tkinter import ttk, filedialog, messagebox, scrolledtext

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common.protocol import (
    encode_message, decode_message,
    create_file_upload_request, create_file_download_request,
    create_list_request, create_message_request, create_broadcast_request,
    STATUS_SUCCESS, STATUS_READY, CHUNK_SIZE
)

class GUIClient:
    def __init__(self, client_num=None, auto_username=None):
        self.socket = None
        self.username = auto_username
        self.running = False
        self.receiver_thread = None
        self.message_queue = queue.Queue()
        self.socket_lock = threading.Lock()
        self.file_operation_active = threading.Event()
        self.client_num = client_num
        self.client_label = f"Client {client_num}" if client_num else "File Sharing Client"
        
        self.root = None
        self.login_window = None
    
    def show_login(self):
        self.login_window = Tk()
        self.login_window.title(f"{self.client_label} - Login")
        self.login_window.geometry("400x310")
        self.login_window.resizable(False, False)
        
        main_frame = Frame(self.login_window, padx=20, pady=20)
        main_frame.pack(fill=BOTH, expand=True)
        
        title_label = Label(
            main_frame,
            text="File Sharing & Messaging System",
            font=("Arial", 14, "bold")
        )
        title_label.pack(pady=(0, 20))
        
        Label(main_frame, text="Server Address:").pack(anchor=W)
        self.host_entry = Entry(main_frame, width=40)
        self.host_entry.insert(0, "localhost")
        self.host_entry.pack(pady=(0, 10))
        
        Label(main_frame, text="Port:").pack(anchor=W)
        self.port_entry = Entry(main_frame, width=40)
        self.port_entry.insert(0, "5555")
        self.port_entry.pack(pady=(0, 10))
        
        Label(main_frame, text="Username:").pack(anchor=W)
        self.username_entry = Entry(main_frame, width=40)
        if self.username:
            self.username_entry.insert(0, self.username)
        self.username_entry.pack(pady=(0, 20))
        
        self.connect_button = Button(
            main_frame,
            text="Connect",
            command=self.attempt_connection,
            bg="#4CAF50",
            fg="black",
            padx=20,
            pady=5
        )
        self.connect_button.pack()
        
        self.username_entry.bind('<Return>', lambda e: self.attempt_connection())
        
        self.login_window.protocol("WM_DELETE_WINDOW", self.on_login_close)
        self.login_window.mainloop()
    
    def attempt_connection(self):
        host = self.host_entry.get().strip()
        port_str = self.port_entry.get().strip()
        username = self.username_entry.get().strip()
        
        if not host:
            messagebox.showerror("Error", "Server address cannot be empty")
            return
        
        if not port_str.isdigit():
            messagebox.showerror("Error", "Port must be a number")
            return
        
        port = int(port_str)
        
        if not username:
            messagebox.showerror("Error", "Username cannot be empty")
            return
        
        self.connect_button.config(state=DISABLED)
        
        if self.connect(host, port, username):
            self.login_window.destroy()
            self.show_main_window()
        else:
            self.connect_button.config(state=NORMAL)
    
    def connect(self, host, port, username):
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((host, port))
            self.socket.settimeout(0.1)
            self.username = username
            
            handshake = {"username": username}
            self.socket.send(encode_message(handshake))
            
            response = decode_message(self.socket)
            if not response or response.get('status') != STATUS_SUCCESS:
                error_msg = response.get('message', 'Connection failed') if response else 'Connection failed'
                messagebox.showerror("Connection Error", error_msg)
                self.socket.close()
                return False
            
            self.running = True
            self.receiver_thread = threading.Thread(target=self.receive_messages)
            self.receiver_thread.daemon = True
            self.receiver_thread.start()
            
            return True
        
        except Exception as e:
            messagebox.showerror("Connection Error", f"Failed to connect: {e}")
            return False
    
    def receive_messages(self):
        while self.running:
            if self.file_operation_active.is_set():
                time.sleep(0.01)
                continue
            
            try:
                message = decode_message(self.socket)
                if not message:
                    break
                
                self.message_queue.put(message)
            
            except socket.timeout:
                continue
            
            except (ConnectionResetError, ConnectionAbortedError, BrokenPipeError):
                if self.running:
                    self.message_queue.put({"type": "error", "content": "Connection lost"})
                break
            
            except ValueError as e:
                error_msg = str(e)
                if "Message too large" in error_msg:
                    print(f"[GUI CLIENT] Fatal error: Socket stream corrupted - {error_msg}")
                    if self.running:
                        self.message_queue.put({"type": "error", "content": "Connection corrupted"})
                    break
                else:
                    print(f"[GUI CLIENT] Error: {error_msg}")
                    break
            
            except Exception as e:
                error_msg = str(e)
                print(f"[GUI CLIENT] Error: {error_msg}")
                if self.running:
                    self.message_queue.put({"type": "error", "content": f"Error: {error_msg}"})
                break
        
        self.running = False
    
    def show_main_window(self):
        self.root = Tk()
        self.root.title(f"{self.client_label} - {self.username}")
        self.root.geometry("900x600")
        
        paned_window = PanedWindow(self.root, orient=HORIZONTAL, sashwidth=5)
        paned_window.pack(fill=BOTH, expand=True)
        
        left_frame = Frame(paned_window, width=450)
        right_frame = Frame(paned_window, width=450)
        
        paned_window.add(left_frame, minsize=300)
        paned_window.add(right_frame, minsize=300)
        
        self.create_chat_section(left_frame)
        self.create_file_section(right_frame)
        
        self.root.protocol("WM_DELETE_WINDOW", self.on_main_close)
        
        self.root.after(100, self.process_message_queue)
        
        self.root.mainloop()
    
    def create_chat_section(self, parent):
        chat_frame = Frame(parent, padx=10, pady=10)
        chat_frame.pack(fill=BOTH, expand=True)
        
        Label(
            chat_frame,
            text="Messages & Chat",
            font=("Arial", 12, "bold")
        ).pack(anchor=W, pady=(0, 5))
        
        self.chat_display = scrolledtext.ScrolledText(
            chat_frame,
            wrap=WORD,
            state=DISABLED,
            height=20,
            font=("Courier", 10)
        )
        self.chat_display.pack(fill=BOTH, expand=True, pady=(0, 10))
        
        self.chat_display.tag_config("notification", foreground="blue")
        self.chat_display.tag_config("private", foreground="green")
        self.chat_display.tag_config("broadcast", foreground="purple")
        self.chat_display.tag_config("error", foreground="red")
        
        input_frame = Frame(chat_frame)
        input_frame.pack(fill=X)
        
        Label(input_frame, text="Recipient:").grid(row=0, column=0, sticky=W, pady=(0, 5))
        self.recipient_entry = Entry(input_frame, width=20)
        self.recipient_entry.grid(row=0, column=1, sticky=W, pady=(0, 5))
        Label(input_frame, text="(leave empty for broadcast)").grid(row=0, column=2, columnspan=2, sticky=W, padx=(5, 0), pady=(0, 5))
        
        Label(input_frame, text="Message:").grid(row=1, column=0, sticky=W)
        self.message_entry = Entry(input_frame, width=40)
        self.message_entry.grid(row=1, column=1, sticky=EW, padx=(0, 5))
        
        input_frame.columnconfigure(1, weight=1)
        
        send_button = Button(
            input_frame,
            text="Send",
            command=self.send_message,
            bg="#2196F3",
            fg="black",
            padx=15,
            pady=5
        )
        send_button.grid(row=1, column=2, sticky=E)
        
        self.message_entry.bind('<Return>', lambda e: self.send_message())
    
    def create_file_section(self, parent):
        file_frame = Frame(parent, padx=10, pady=10)
        file_frame.pack(fill=BOTH, expand=True)
        
        Label(
            file_frame,
            text="File Management",
            font=("Arial", 12, "bold")
        ).pack(anchor=W, pady=(0, 5))
        
        list_frame = Frame(file_frame)
        list_frame.pack(fill=BOTH, expand=True, pady=(0, 10))
        
        scrollbar = Scrollbar(list_frame)
        scrollbar.pack(side=RIGHT, fill=Y)
        
        self.file_listbox = Listbox(
            list_frame,
            yscrollcommand=scrollbar.set,
            font=("Courier", 10)
        )
        self.file_listbox.pack(side=LEFT, fill=BOTH, expand=True)
        scrollbar.config(command=self.file_listbox.yview)
        
        self.file_listbox.bind('<Double-Button-1>', lambda e: self.download_file())
        
        button_frame = Frame(file_frame)
        button_frame.pack(fill=X, pady=(0, 10))
        
        refresh_button = Button(
            button_frame,
            text="Refresh List",
            command=self.refresh_file_list,
            bg="#9E9E9E",
            fg="black",
            padx=10,
            pady=5
        )
        refresh_button.pack(side=LEFT, padx=(0, 5))
        
        upload_button = Button(
            button_frame,
            text="Upload File",
            command=self.upload_file,
            bg="#4CAF50",
            fg="black",
            padx=10,
            pady=5
        )
        upload_button.pack(side=LEFT, padx=(0, 5))
        
        download_button = Button(
            button_frame,
            text="Download Selected",
            command=self.download_file,
            bg="#FF9800",
            fg="black",
            padx=10,
            pady=5
        )
        download_button.pack(side=LEFT)
        
        self.progress_bar = ttk.Progressbar(
            file_frame,
            mode='determinate',
            length=300
        )
        self.progress_bar.pack(fill=X, pady=(0, 5))
        
        self.status_label = Label(
            file_frame,
            text="Ready - Click 'Refresh List' to load files",
            anchor=W,
            relief=SUNKEN,
            font=("Arial", 9)
        )
        self.status_label.pack(fill=X)
    
    def process_message_queue(self):
        try:
            while not self.message_queue.empty():
                message = self.message_queue.get_nowait()
                self.display_message(message)
        except:
            pass
        
        if self.running:
            self.root.after(100, self.process_message_queue)
        else:
            messagebox.showwarning("Connection Lost", "Connection to server was lost")
            self.root.destroy()
    
    def display_message(self, message):
        msg_type = message.get('type')
        
        self.chat_display.config(state=NORMAL)
        
        if msg_type == 'message':
            sender = message.get('sender')
            content = message.get('content')
            timestamp = message.get('timestamp')
            text = f"[PRIVATE] {sender} ({timestamp}): {content}\n"
            self.chat_display.insert(END, text, "private")
        
        elif msg_type == 'broadcast':
            sender = message.get('sender')
            content = message.get('content')
            timestamp = message.get('timestamp')
            text = f"[BROADCAST] {sender} ({timestamp}): {content}\n"
            self.chat_display.insert(END, text, "broadcast")
        
        elif msg_type == 'notification':
            content = message.get('content')
            text = f"[NOTIFICATION] {content}\n"
            self.chat_display.insert(END, text, "notification")
        
        elif msg_type == 'error':
            content = message.get('content')
            text = f"[ERROR] {content}\n"
            self.chat_display.insert(END, text, "error")
        
        self.chat_display.config(state=DISABLED)
        self.chat_display.see(END)
    
    def send_message(self):
        recipient = self.recipient_entry.get().strip()
        content = self.message_entry.get().strip()
        
        if not content:
            return
        
        def send_thread():
            try:
                with self.socket_lock:
                    if recipient:
                        request = create_message_request(recipient, content)
                        self.socket.send(encode_message(request))
                        
                        self.root.after(0, lambda: self.chat_display.config(state=NORMAL))
                        self.root.after(0, lambda: self.chat_display.insert(END, f"[TO {recipient}] You: {content}\n", "private"))
                        self.root.after(0, lambda: self.chat_display.config(state=DISABLED))
                        self.root.after(0, lambda: self.chat_display.see(END))
                    else:
                        request = create_broadcast_request(content)
                        self.socket.send(encode_message(request))
                        
                        self.root.after(0, lambda: self.chat_display.config(state=NORMAL))
                        self.root.after(0, lambda: self.chat_display.insert(END, f"[BROADCAST] You: {content}\n", "broadcast"))
                        self.root.after(0, lambda: self.chat_display.config(state=DISABLED))
                        self.root.after(0, lambda: self.chat_display.see(END))
            
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Error", f"Failed to send message: {e}"))
        
        self.message_entry.delete(0, END)
        
        threading.Thread(target=send_thread, daemon=True).start()
    
    def refresh_file_list(self):
        def refresh_thread():
            try:
                self.update_status("Refreshing file list...")
                
                self.file_operation_active.set()
                time.sleep(0.05)
                
                try:
                    with self.socket_lock:
                        self.socket.settimeout(None)
                        
                        request = create_list_request()
                        self.socket.send(encode_message(request))
                        
                        response = decode_message(self.socket)
                        if not response or response.get('status') != STATUS_SUCCESS:
                            error_msg = response.get('message', 'List failed') if response else 'List failed'
                            self.root.after(0, lambda: messagebox.showerror("Error", error_msg))
                            self.update_status("Ready - Click 'Refresh List' to load files")
                            return
                        
                        files = response.get('data', {}).get('files', [])
                finally:
                    self.socket.settimeout(0.1)
                    self.file_operation_active.clear()
                
                self.root.after(0, lambda: self.update_file_list(files))
                self.update_status("Ready")
            
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Error", f"Failed to refresh: {e}"))
                self.update_status("Ready - Click 'Refresh List' to load files")
        
        threading.Thread(target=refresh_thread, daemon=True).start()
    
    def update_file_list(self, files):
        self.file_listbox.delete(0, END)
        
        for file_info in files:
            name = file_info.get('name')
            size = file_info.get('size_human')
            display_text = f"{name:<40} {size:>15}"
            self.file_listbox.insert(END, display_text)
            self.file_listbox.itemconfig(END, {'bg': '#f0f0f0'})
    
    def upload_file(self):
        filename = filedialog.askopenfilename(title="Select file to upload")
        
        if not filename:
            return
        
        def upload_thread():
            try:
                filesize = os.path.getsize(filename)
                basename = os.path.basename(filename)
                
                self.update_status(f"Uploading '{basename}'...")
                self.progress_bar['value'] = 0
                
                self.file_operation_active.set()
                time.sleep(0.05)
                
                try:
                    with self.socket_lock:
                        self.socket.settimeout(None)
                        
                        request = create_file_upload_request(basename, filesize)
                        self.socket.send(encode_message(request))
                        
                        response = decode_message(self.socket)
                        if not response or response.get('status') != STATUS_READY:
                            error_msg = response.get('message', 'Upload failed') if response else 'Upload failed'
                            self.root.after(0, lambda: messagebox.showerror("Error", error_msg))
                            self.update_status("Ready - Click 'Refresh List' to load files")
                            return
                        
                        with open(filename, 'rb') as f:
                            sent = 0
                            while sent < filesize:
                                chunk = f.read(CHUNK_SIZE)
                                if not chunk:
                                    break
                                self.socket.send(chunk)
                                sent += len(chunk)
                                
                                progress = (sent / filesize) * 100
                                self.root.after(0, lambda p=progress: self.update_progress(p))
                        
                        response = decode_message(self.socket)
                        if response and response.get('status') == STATUS_SUCCESS:
                            self.root.after(0, lambda: messagebox.showinfo("Success", response.get('message')))
                            self.root.after(0, self.refresh_file_list)
                        else:
                            error_msg = response.get('message', 'Upload failed') if response else 'Upload failed'
                            self.root.after(0, lambda: messagebox.showerror("Error", error_msg))
                finally:
                    self.socket.settimeout(0.1)
                    self.file_operation_active.clear()
                
                self.update_status("Ready - Click 'Refresh List' to load files")
                self.update_progress(0)
            
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Error", f"Upload failed: {e}"))
                self.update_status("Ready - Click 'Refresh List' to load files")
                self.update_progress(0)
        
        threading.Thread(target=upload_thread, daemon=True).start()
    
    def download_file(self):
        selection = self.file_listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a file to download")
            return
        
        selected_text = self.file_listbox.get(selection[0])
        filename = selected_text.split()[0]
        
        save_path = filedialog.asksaveasfilename(
            defaultextension="",
            initialfile=filename,
            title="Save file as"
        )
        
        if not save_path:
            return
        
        def download_thread():
            try:
                self.update_status(f"Downloading '{filename}'...")
                self.progress_bar['value'] = 0
                
                self.file_operation_active.set()
                time.sleep(0.05)
                
                try:
                    with self.socket_lock:
                        self.socket.settimeout(None)
                        
                        request = create_file_download_request(filename)
                        self.socket.send(encode_message(request))
                        
                        response = decode_message(self.socket)
                        if not response or response.get('status') != STATUS_SUCCESS:
                            error_msg = response.get('message', 'Download failed') if response else 'Download failed'
                            self.root.after(0, lambda: messagebox.showerror("Error", error_msg))
                            self.update_status("Ready - Click 'Refresh List' to load files")
                            return
                        
                        filesize = response.get('data', {}).get('size', 0)
                        
                        file_data = b''
                        remaining = filesize
                        
                        while remaining > 0:
                            chunk_size = min(CHUNK_SIZE, remaining)
                            chunk = self.socket.recv(chunk_size)
                            if not chunk:
                                break
                            file_data += chunk
                            remaining -= len(chunk)
                            
                            progress = ((filesize - remaining) / filesize) * 100
                            self.root.after(0, lambda p=progress: self.update_progress(p))
                    
                    with open(save_path, 'wb') as f:
                        f.write(file_data)
                    
                    self.root.after(0, lambda: messagebox.showinfo("Success", f"File '{filename}' downloaded successfully"))
                finally:
                    self.socket.settimeout(0.1)
                    self.file_operation_active.clear()
                
                self.update_status("Ready - Click 'Refresh List' to load files")
                self.update_progress(0)
            
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Error", f"Download failed: {e}"))
                self.update_status("Ready - Click 'Refresh List' to load files")
                self.update_progress(0)
        
        threading.Thread(target=download_thread, daemon=True).start()
    
    def update_status(self, text):
        if self.root:
            self.root.after(0, lambda: self.status_label.config(text=text))
    
    def update_progress(self, value):
        if self.root:
            self.progress_bar['value'] = value
    
    def on_login_close(self):
        self.login_window.destroy()
    
    def on_main_close(self):
        self.disconnect()
        self.root.destroy()
    
    def disconnect(self):
        self.running = False
        
        if self.socket:
            try:
                self.socket.close()
            except:
                pass


def main():
    parser = argparse.ArgumentParser(description='File Sharing GUI Client')
    parser.add_argument('-n', '--client-num', type=int, 
                        help='Client number (e.g., 1, 2, 3) for window title')
    parser.add_argument('-u', '--username', type=str,
                        help='Username for auto-login (optional)')
    
    args = parser.parse_args()
    
    client = GUIClient(client_num=args.client_num, auto_username=args.username)
    client.show_login()


if __name__ == "__main__":
    main()

