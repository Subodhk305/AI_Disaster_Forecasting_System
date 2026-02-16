import React, { useState, useEffect } from 'react'
import MapView from './MapView'
import GlassCard from '../components/GlassCard'
import api from '../api/axiosConfig'

function AdminDashboard() {
  const [stats, setStats] = useState(null)
  
  useEffect(() => {
    api.get('/admin/system/stats').then(res => setStats(res.data))
  }, [])
  
  return (
    <div style={{ padding: '20px', background: '#0a0a0f', minHeight: '100vh' }}>
      <h1 style={{ color: '#00d9ff', marginBottom: '20px' }}>
        Admin Dashboard
      </h1>
      
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '20px', marginBottom: '20px' }}>
        <GlassCard style={{ padding: '20px', textAlign: 'center' }}>
          <h3>{stats?.total_predictions || 0}</h3>
          <p>Total Predictions</p>
        </GlassCard>
        <GlassCard style={{ padding: '20px', textAlign: 'center' }}>
          <h3>{stats?.active_alerts || 0}</h3>
          <p>Active Alerts</p>
        </GlassCard>
        <GlassCard style={{ padding: '20px', textAlign: 'center' }}>
          <h3>{stats?.total_depots || 0}</h3>
          <p>Depots</p>
        </GlassCard>
        <GlassCard style={{ padding: '20px', textAlign: 'center' }}>
          <h3>{stats?.total_users || 0}</h3>
          <p>Users</p>
        </GlassCard>
      </div>
      
      <GlassCard style={{ height: '600px' }}>
        <MapView />
      </GlassCard>
    </div>
  )
}

export default AdminDashboard