"""
WebSocket Connection Manager for real-time alerts
"""
from fastapi import WebSocket
from typing import List, Dict, Set
import json
from datetime import datetime
import asyncio

class ConnectionManager:
    """Manages WebSocket connections and message broadcasting"""
    
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.subscriptions: Dict[WebSocket, Set[str]] = {}
    
    async def connect(self, websocket: WebSocket):
        """Accept new WebSocket connection"""
        await websocket.accept()
        self.active_connections.append(websocket)
        self.subscriptions[websocket] = set()
    
    def disconnect(self, websocket: WebSocket):
        """Remove WebSocket connection"""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        if websocket in self.subscriptions:
            del self.subscriptions[websocket]
    
    async def send_personal_message(self, message: dict, websocket: WebSocket):
        """Send message to specific client"""
        try:
            await websocket.send_json(message)
        except Exception as e:
            print(f"Error sending message: {e}")
            self.disconnect(websocket)
    
    async def broadcast(self, message: dict):
        """Broadcast message to all connected clients"""
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                disconnected.append(connection)
        
        # Clean up disconnected clients
        for conn in disconnected:
            self.disconnect(conn)
    
    async def broadcast_to_subscribers(self, topic: str, message: dict):
        """Broadcast to clients subscribed to specific topic"""
        disconnected = []
        for connection, topics in self.subscriptions.items():
            if topic in topics:
                try:
                    await connection.send_json(message)
                except Exception:
                    disconnected.append(connection)
        
        for conn in disconnected:
            self.disconnect(conn)
    
    async def subscribe(self, websocket: WebSocket, topics: List[str]):
        """Subscribe client to topics"""
        if websocket in self.subscriptions:
            self.subscriptions[websocket].update(topics)
    
    async def unsubscribe(self, websocket: WebSocket, topics: List[str]):
        """Unsubscribe client from topics"""
        if websocket in self.subscriptions:
            self.subscriptions[websocket] -= set(topics)
    
    async def disconnect_all(self):
        """Disconnect all clients gracefully"""
        for connection in list(self.active_connections):
            try:
                await connection.close()
            except Exception:
                pass
            self.disconnect(connection)
