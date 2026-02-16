const WS_URL = import.meta.env.VITE_WS_URL || 'ws://localhost:8000/ws'

class WebSocketManager {
  constructor() {
    this.ws = null
    this.listeners = []
  }
  
  connect() {
    this.ws = new WebSocket(WS_URL)
    
    this.ws.onmessage = (event) => {
      const data = JSON.parse(event.data)
      this.listeners.forEach(callback => callback(data))
    }
    
    this.ws.onerror = (error) => console.error('WebSocket error:', error)
  }
  
  subscribe(callback) {
    this.listeners.push(callback)
  }
  
  send(data) {
    if (this.ws?.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(data))
    }
  }
}

export default new WebSocketManager()