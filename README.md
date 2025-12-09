# Concurrent File Sharing and Messaging System

A multithreaded client-server application that enables multiple clients to share files and exchange messages in real-time. Built with Python using socket programming, threading, and tkinter for the GUI.

## Requirements

- Python 3.7 or higher
- tkinter (usually pre-installed with Python, required for GUI client only)

All other dependencies are part of Python's standard library.

## Installation

1. Clone or download this project

2. Navigate to the project directory:
   ```bash
   cd 6050_final_project
   ```

3. Verify Python version:
   ```bash
   python3 --version
   ```
   Ensure you have Python 3.7 or higher.

4. (Optional) Set up a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On macOS/Linux
   # or
   venv\Scripts\activate  # On Windows
   ```

5. Verify tkinter is installed (for GUI client):
   ```bash
   python3 -m tkinter
   ```
   If this command fails, install tkinter using your system's package manager.

No additional packages need to be installed as the project uses only standard library modules.

## Usage

### Quick Start (Automated)

To launch the server and multiple GUI clients automatically:

```bash
chmod +x run_all.sh
./run_all.sh
```

This will start the server and 3 GUI clients (Alice, Bob, and Charlie) in separate terminal windows.

### Starting the Server

1. Open a terminal and navigate to the project directory
2. Activate virtual environment (if using one):
   ```bash
   source venv/bin/activate
   ```
3. Run the server:
   ```bash
   python3 server/server.py
   ```
4. The server will start listening on port 5555 by default
5. You should see:
   ```
   [SERVER] Server started on 0.0.0.0:5555
   [SERVER] Waiting for connections...
   ```

### Using the CLI Client

1. Open a new terminal window
2. Navigate to the project directory and activate virtual environment (if using one)
3. Run the CLI client:
   ```bash
   python3 client/client_cli.py
   ```
4. Enter connection details:
   - Server address (default: localhost)
   - Port (default: 5555)
   - Your username

5. Available commands:
   - `upload <filename>` - Upload a file to the server
   - `download <filename>` - Download a file from the server
   - `list` - List all available files on the server
   - `msg <username> <message>` - Send a private message to a user
   - `broadcast <message>` - Broadcast a message to all users
   - `help` - Show available commands
   - `exit` - Disconnect and exit

### Using the GUI Client

1. Navigate to the project directory and activate virtual environment (if using one)
2. Run the GUI client:
   ```bash
   python3 client/client_gui.py
   ```
3. Enter connection details in the login window:
   - Server Address (default: localhost)
   - Port (default: 5555)
   - Username
4. Click "Connect"

5. The main window has two sections:
   
   **Left Side - Chat/Messaging:**
   - View all messages and notifications
   - Enter recipient username for private messages (leave empty for broadcast)
   - Type your message and click "Send" or press Enter
   
   **Right Side - File Management:**
   - View list of available files on the server
   - Click "Refresh List" to update the file list
   - Click "Upload File" to select and upload a file
   - Select a file and click "Download Selected" (or double-click) to download
   - Progress bar shows upload/download progress
