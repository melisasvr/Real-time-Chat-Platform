# Real-time Chat Platform
- A modern, full-featured real-time chat application built with WebSocket technology. This platform provides instant messaging capabilities with personal chat history, emoji support, and a beautiful user interface.

## Features
### ✨ Core Features
- **Real-time messaging** - Instant message delivery using WebSocket connections
- **Multiple chat rooms** - Create or join different chat rooms
- **Personal chat history** - Each user's conversation history is saved locally
- **Emoji picker** - Wide selection of emojis with easy insertion
- **Responsive design** - Full-screen interface optimized for all devices
- **Connection status** - Live connection indicator
- **Clean user experience** - New users start with a blank chat, returning users can access their history

### 🎨 User Interface
- Modern gradient design with smooth animations
- Fullscreen chat interface for maximum conversation space
- Intuitive message bubbles (your messages vs others)
- System notifications for user join/leave events
- Glassmorphism effects and hover animations

### 📱 User Experience
- **New Users**: Fresh, clean start with no previous conversations visible
- **Returning Users**: Access personal chat history via History button
- **Privacy**: Each user only sees their own message history
- **Easy Navigation**: Simple username entry to join chat rooms

## Installation & Setup

### Prerequisites
- Python 3.7 or higher
- Modern web browser (Chrome, Firefox, Safari, Edge)

### Server Setup

1. **Install Dependencies**
   ```bash
   pip install websockets asyncio
   ```

2. **Run the Server**
   ```bash
   python chat_server.py
   ```
   
   The server will start on `localhost:8765` and display:
   ```
   Starting WebSocket server on localhost:8765
   Chat server is running...
   ```

### Client Setup

1. **Open the HTML File**
   - Simply open `chat_client.html` in your web browser
   - Or serve it through a local web server for better performance

2. **Join the Chat**
   - Enter your username
   - Optionally specify a room ID (defaults to "general")
   - Click "Join Chat"

## Usage Guide

### Getting Started
1. Start the server by running `python chat_server.py`
2. Open `chat_client.html` in your browser
3. Enter your username and click "Join Chat"
4. Start messaging!

### Chat Features

#### **Sending Messages**
- Type your message in the input field
- Press Enter or click "Send"
- Your messages appear on the right (blue gradient)
- Others' messages appear on the left (white background)

#### **Using Emojis**
- Click the 😊 button to open emoji picker
- Select any emoji to insert at cursor position
- Emoji picker closes automatically after selection

#### **Viewing Chat History**
- Click the "📜 History" button (top-left corner)
- View your last 20 messages with timestamps
- Clear your history using the "Clear" button
- History is personal - only you can see your messages

#### **Room Management**
- Default room is "general"
- Specify custom room ID when joining
- System messages show when users join/leave
- Each room maintains separate conversations

### Connection Status
- **Green dot + "Connected"**: Active connection to server
- **Red dot + "Disconnected"**: Connection lost, auto-reconnection in progress

## Technical Architecture

### Server (`chat_server.py`)
- **WebSocket Server**: Built with Python's `websockets` library
- **Room Management**: Multiple chat rooms with separate message histories
- **Message Broadcasting**: Efficient message distribution to room members
- **Connection Handling**: Graceful connect/disconnect management
- **Logging**: Comprehensive server activity logging

### Client (`chat_client.html`)
- **WebSocket Client**: Real-time bidirectional communication
- **Local Storage**: Personal chat history stored in browser
- **Modern CSS**: Gradient backgrounds, animations, responsive design
- **JavaScript**: Event handling, message management, UI interactions

### Message Types
```javascript
// Join room
{
  "type": "join_room",
  "room_id": "general",
  "username": "John"
}

// Chat message
{
  "type": "chat_message", 
  "username": "John",
  "message": "Hello everyone!"
}

// System notifications
{
  "type": "system",
  "message": "Connected to chat server"
}
```

## Customization Options

### Styling
- Modify CSS gradients in the `<style>` section
- Change color schemes by updating CSS variables
- Adjust animations and transitions
- Resize emoji picker or message containers

### Functionality
- **Message Limits**: Server keeps last 100 messages per room
- **History Limits**: Client stores last 50 messages per user
- **Reconnection**: Auto-reconnect every 3 seconds on disconnect
- **Username Length**: Max 20 characters
- **Message Length**: Max 500 characters

### Server Configuration
```python
# Change server host/port
websockets.serve(chat_server.handle_client, "0.0.0.0", 8080)

# Adjust message history limit
if len(self.message_history) > 200:  # Increase from 100
    self.message_history = self.message_history[-200:]
```

## Troubleshooting

### Common Issues

**"Not connected to server" error**
- Ensure `chat_server.py` is running
- Check that server is on `localhost:8765`
- Verify no firewall blocking the connection

**History not saving**
- Check browser's localStorage is enabled
- Clear browser cache and try again
- Ensure username is entered correctly

**Messages not appearing**
- Refresh the page and rejoin
- Check browser console for JavaScript errors
- Verify WebSocket connection status

**Connection keeps dropping**
- Check network stability
- Server logs will show disconnection reasons
- Auto-reconnection should restore connection

### Browser Compatibility
- ✅ Chrome 76+
- ✅ Firefox 72+  
- ✅ Safari 13+
- ✅ Edge 79+

## Security Notes
- This is a demonstration application
- Messages are not encrypted
- No user authentication implemented
- Suitable for local networks or development only
- For production use, implement HTTPS/WSS and authentication

## License
- This project is open source and available under the [MIT License](LICENSE).

## Contributing
- Feel free to submit issues, feature requests, or pull requests to improve this chat platform!

---

**Enjoy chatting! 💬✨**
