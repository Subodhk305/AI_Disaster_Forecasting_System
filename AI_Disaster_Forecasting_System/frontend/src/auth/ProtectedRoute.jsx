import React from 'react'
import { Navigate } from 'react-router-dom'

function ProtectedRoute({ children, role }) {
  const userRole = localStorage.getItem('role')
  const token = localStorage.getItem('access_token')
  
  if (!token) return <Navigate to="/" />
  if (role && userRole !== role) return <Navigate to="/" />
  
  return children
}

export default ProtectedRoute