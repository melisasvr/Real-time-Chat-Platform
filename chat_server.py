import asyncio
import websockets
import json
import logging
from datetime import datetime
from typing import Dict, Set
import uuid

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ChatRoom:
    def __init__(self, room_id: str, name: str):
        self.room_id = room_id
        self.name = name
        self.clients: Set[websockets.WebSocketServerProtocol] = set()
        self.message_history = []
    
    def add_client(self, websocket):
        self.clients.add(websocket)
        logger.info(f"Client joined room {self.name}. Total clients: {len(self.clients)}")
    
    def remove_client(self, websocket):
        self.clients.discard(websocket)
        logger.info(f"Client left room {self.name}. Total clients: {len(self.clients)}")
    
    async def broadcast(self, message: dict, sender_ws=None):
        """Broadcast message to all clients in the room except sender"""
        if not self.clients:
            return
        
        # Add message to history
        self.message_history.append(message)
        
        # Keep only last 100 messages
        if len(self.message_history) > 100:
            self.message_history = self.message_history[-100:]
        
        # Broadcast to all clients except sender
        disconnected = set()
        for client in self.clients:
            if client != sender_ws:
                try:
                    await client.send(json.dumps(message))
                except websockets.exceptions.ConnectionClosed:
                    disconnected.add(client)
        
        # Remove disconnected clients
        self.clients -= disconnected

class ChatServer:
    def __init__(self):
        self.rooms: Dict[str, ChatRoom] = {}
        self.client_rooms: Dict[websockets.WebSocketServerProtocol, str] = {}
        
        # Create default room
        default_room = ChatRoom("general", "General")
        self.rooms["general"] = default_room
    
    def get_or_create_room(self, room_id: str, room_name: str = None) -> ChatRoom:
        if room_id not in self.rooms:
            name = room_name or f"Room {room_id}"
            self.rooms[room_id] = ChatRoom(room_id, name)
        return self.rooms[room_id]
    
    async def handle_client(self, websocket, path):
        """Handle new client connection"""
        client_id = str(uuid.uuid4())
        logger.info(f"New client connected: {client_id}")
        
        try:
            # Send welcome message
            welcome_msg = {
                "type": "system",
                "message": "Connected to chat server",
                "client_id": client_id,
                "timestamp": datetime.now().isoformat()
            }
            await websocket.send(json.dumps(welcome_msg))
            
            # Handle incoming messages
            async for message in websocket:
                try:
                    data = json.loads(message)
                    await self.process_message(websocket, data, client_id)
                except json.JSONDecodeError:
                    error_msg = {
                        "type": "error",
                        "message": "Invalid JSON format",
                        "timestamp": datetime.now().isoformat()
                    }
                    await websocket.send(json.dumps(error_msg))
                
        except websockets.exceptions.ConnectionClosed:
            logger.info(f"Client {client_id} disconnected")
        finally:
            await self.handle_disconnect(websocket)
    
    async def process_message(self, websocket, data: dict, client_id: str):
        """Process incoming message from client"""
        message_type = data.get("type")
        
        if message_type == "join_room":
            await self.handle_join_room(websocket, data, client_id)
        
        elif message_type == "chat_message":
            await self.handle_chat_message(websocket, data, client_id)
        
        elif message_type == "get_history":
            await self.handle_get_history(websocket, data)
        
        else:
            error_msg = {
                "type": "error",
                "message": f"Unknown message type: {message_type}",
                "timestamp": datetime.now().isoformat()
            }
            await websocket.send(json.dumps(error_msg))
    
    async def handle_join_room(self, websocket, data: dict, client_id: str):
        """Handle client joining a room"""
        room_id = data.get("room_id", "general")
        username = data.get("username", f"User_{client_id[:8]}")
        
        # Leave current room if any
        if websocket in self.client_rooms:
            current_room_id = self.client_rooms[websocket]
            current_room = self.rooms.get(current_room_id)
            if current_room:
                current_room.remove_client(websocket)
        
        # Join new room
        room = self.get_or_create_room(room_id)
        room.add_client(websocket)
        self.client_rooms[websocket] = room_id
        
        # Send join confirmation
        join_msg = {
            "type": "room_joined",
            "room_id": room_id,
            "room_name": room.name,
            "username": username,
            "timestamp": datetime.now().isoformat()
        }
        await websocket.send(json.dumps(join_msg))
        
        # Broadcast user joined message
        user_joined_msg = {
            "type": "user_joined",
            "username": username,
            "room_id": room_id,
            "timestamp": datetime.now().isoformat()
        }
        await room.broadcast(user_joined_msg, websocket)
    
    async def handle_chat_message(self, websocket, data: dict, client_id: str):
        """Handle chat message"""
        room_id = self.client_rooms.get(websocket)
        if not room_id:
            error_msg = {
                "type": "error",
                "message": "You must join a room first",
                "timestamp": datetime.now().isoformat()
            }
            await websocket.send(json.dumps(error_msg))
            return
        
        room = self.rooms.get(room_id)
        if not room:
            return
        
        message = {
            "type": "chat_message",
            "username": data.get("username", f"User_{client_id[:8]}"),
            "message": data.get("message", ""),
            "room_id": room_id,
            "timestamp": datetime.now().isoformat()
        }
        
        # Broadcast to room
        await room.broadcast(message, websocket)
    
    async def handle_get_history(self, websocket, data: dict):
        """Send message history to client"""
        room_id = self.client_rooms.get(websocket)
        if not room_id:
            return
        
        room = self.rooms.get(room_id)
        if not room:
            return
        
        history_msg = {
            "type": "message_history",
            "room_id": room_id,
            "messages": room.message_history,
            "timestamp": datetime.now().isoformat()
        }
        await websocket.send(json.dumps(history_msg))
    
    async def handle_disconnect(self, websocket):
        """Handle client disconnection"""
        room_id = self.client_rooms.get(websocket)
        if room_id and room_id in self.rooms:
            room = self.rooms[room_id]
            room.remove_client(websocket)
            
            # Clean up
            if websocket in self.client_rooms:
                del self.client_rooms[websocket]

# Server startup
async def start_server():
    chat_server = ChatServer()
    
    logger.info("Starting WebSocket server on localhost:8765")
    async with websockets.serve(chat_server.handle_client, "localhost", 8765):
        logger.info("Chat server is running...")
        await asyncio.Future()  # Run forever

if __name__ == "__main__":
    try:
        asyncio.run(start_server())
    except KeyboardInterrupt:
        logger.info("Server stopped by user")