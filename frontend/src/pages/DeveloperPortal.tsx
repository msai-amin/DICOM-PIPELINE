import { ModelManager } from '../components/developer/ModelManager'
import { TestRunner } from '../components/developer/TestRunner'
import { ValidationDashboard } from '../components/developer/ValidationDashboard'
import { MetricsViewer } from '../components/developer/MetricsViewer'

export function DeveloperPortal() {
  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-white">Developer Portal</h1>
        <p className="text-gray-400 mt-1">
          Manage models, run tests, and monitor pipeline performance
        </p>
      </div>

      {/* Main Grid */}
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        {/* Left Column */}
        <div className="space-y-6">
          <ModelManager />
          <TestRunner />
        </div>

        {/* Right Column */}
        <div className="space-y-6">
          <ValidationDashboard />
          <MetricsViewer />
        </div>
      </div>
    </div>
  )
}

