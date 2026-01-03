import { Routes, Route, Navigate } from 'react-router-dom'
import { Layout } from './components/shared/Layout'
import { SurgeonDashboard } from './pages/SurgeonDashboard'
import { DeveloperPortal } from './pages/DeveloperPortal'

function App() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<Navigate to="/surgeon" replace />} />
        <Route path="/surgeon" element={<SurgeonDashboard />} />
        <Route path="/developer" element={<DeveloperPortal />} />
      </Routes>
    </Layout>
  )
}

export default App

