echo "Starting File Sharing and Messaging System..."
echo "=============================================="

# Get the current directory
PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "Project directory: $PROJECT_DIR"
echo ""
echo "This will open 4 windows:"
echo "  1. Server"
echo "  2. Client 1 GUI (Alice)"
echo "  3. Client 2 GUI (Bob)"
echo "  4. Client 3 GUI (Charlie)"
echo ""
echo "Press Enter to continue or Ctrl+C to cancel..."
read

# macOS version using osascript
if [[ "$OSTYPE" == "darwin"* ]]; then
    echo "Launching on macOS..."
    
    # Terminal 1: Server
    osascript -e "tell app \"Terminal\" to do script \"cd '$PROJECT_DIR' && source venv/bin/activate && echo 'Starting Server...' && python server/server.py\""
    
    # Wait for server to start
    sleep 2
    
    # Terminal 2: GUI Client 1 (Alice)
    osascript -e "tell app \"Terminal\" to do script \"cd '$PROJECT_DIR' && source venv/bin/activate && echo 'Starting Client 1 - Alice...' && python client/client_gui.py --client-num 1 --username Alice\""
    
    # Wait a moment
    sleep 1
    
    # Terminal 3: GUI Client 2 (Bob)
    osascript -e "tell app \"Terminal\" to do script \"cd '$PROJECT_DIR' && source venv/bin/activate && echo 'Starting Client 2 - Bob...' && python client/client_gui.py --client-num 2 --username Bob\""
    
    # Wait a moment
    sleep 1
    
    # Terminal 4: GUI Client 3 (Charlie)
    osascript -e "tell app \"Terminal\" to do script \"cd '$PROJECT_DIR' && source venv/bin/activate && echo 'Starting Client 3 - Charlie...' && python client/client_gui.py --client-num 3 --username Charlie\""
    
    echo " All GUI clients launched!"
    echo ""
    echo "Watch for the GUI windows to appear."
    echo "Each window title shows: 'Client 1', 'Client 2', 'Client 3'"
    echo ""
    echo "To stop all components:"
    echo "  - GUI Clients: Close the windows"
    echo "  - Server: Press Ctrl+C in server terminal"

# Linux version using gnome-terminal or xterm
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    echo "Launching on Linux..."
    
    if command -v gnome-terminal &> /dev/null; then
        # Using gnome-terminal
        gnome-terminal -- bash -c "cd '$PROJECT_DIR' && source venv/bin/activate && echo 'Starting Server...' && python server/server.py; exec bash"
        sleep 2
        gnome-terminal -- bash -c "cd '$PROJECT_DIR' && source venv/bin/activate && echo 'Starting Client 1 - Alice...' && python client/client_gui.py --client-num 1 --username Alice; exec bash"
        sleep 1
        gnome-terminal -- bash -c "cd '$PROJECT_DIR' && source venv/bin/activate && echo 'Starting Client 2 - Bob...' && python client/client_gui.py --client-num 2 --username Bob; exec bash"
        sleep 1
        gnome-terminal -- bash -c "cd '$PROJECT_DIR' && source venv/bin/activate && echo 'Starting Client 3 - Charlie...' && python client/client_gui.py --client-num 3 --username Charlie; exec bash"
    elif command -v xterm &> /dev/null; then
        # Using xterm
        xterm -e "cd '$PROJECT_DIR' && source venv/bin/activate && python server/server.py" &
        sleep 2
        xterm -e "cd '$PROJECT_DIR' && source venv/bin/activate && python client/client_gui.py --client-num 1 --username Alice" &
        sleep 1
        xterm -e "cd '$PROJECT_DIR' && source venv/bin/activate && python client/client_gui.py --client-num 2 --username Bob" &
        sleep 1
        xterm -e "cd '$PROJECT_DIR' && source venv/bin/activate && python client/client_gui.py --client-num 3 --username Charlie" &
    else
        echo "Error: No suitable terminal emulator found (tried gnome-terminal and xterm)"
        exit 1
    fi
    
    echo " All terminals launched!"

else
    echo "Unsupported OS: $OSTYPE"
    echo "Please manually open 4 terminals and run:"
    echo ""
    echo "Terminal 1: python server/server.py"
    echo "Terminal 2: python client/client_gui.py --client-num 1 --username Alice"
    echo "Terminal 3: python client/client_gui.py --client-num 2 --username Bob"
    echo "Terminal 4: python client/client_gui.py --client-num 3 --username Charlie"
    exit 1
fi

echo ""
echo "System is now running! Check the opened windows."

