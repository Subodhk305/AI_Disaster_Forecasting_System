import React from 'react'

function NeonButton({ children, onClick }) {
  return (
    <button
      onClick={onClick}
      className="neon-glow"
      style={{
        padding: '10px 20px',
        background: 'transparent',
        border: '2px solid #00d9ff',
        color: '#00d9ff',
        borderRadius: '8px',
        cursor: 'pointer',
        transition: 'all 0.3s'
      }}
    >
      {children}
    </button>
  )
}

export default NeonButton