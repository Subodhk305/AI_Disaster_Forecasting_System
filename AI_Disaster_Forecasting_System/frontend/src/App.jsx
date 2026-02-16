import React from 'react'
import { BrowserRouter, Routes, Route } from 'react-router-dom'
import Login from './auth/Login'
import ProtectedRoute from './auth/ProtectedRoute'
import AdminDashboard from './dashboard/AdminDashboard'
import OperatorDashboard from './dashboard/OperatorDashboard'
import ViewerDashboard from './dashboard/ViewerDashboard'

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Login />} />
        <Route path="/admin" element={
          <ProtectedRoute role="admin">
            <AdminDashboard />
          </ProtectedRoute>
        } />
        <Route path="/operator" element={
          <ProtectedRoute role="operator">
            <OperatorDashboard />
          </ProtectedRoute>
        } />
        <Route path="/viewer" element={
          <ProtectedRoute role="viewer">
            <ViewerDashboard />
          </ProtectedRoute>
        } />
      </Routes>
    </BrowserRouter>
  )
}

export default App