import React from 'react'
import MapView from './MapView'
import GlassCard from '../components/GlassCard'

function OperatorDashboard() {
  return (
    <div style={{ padding: '20px', background: '#0a0a0f', minHeight: '100vh' }}>
      <h1 style={{ color: '#00d9ff', marginBottom: '20px' }}>
        Operator Dashboard
      </h1>
      <GlassCard style={{ height: '700px' }}>
        <MapView />
      </GlassCard>
    </div>
  )
}

export default OperatorDashboard