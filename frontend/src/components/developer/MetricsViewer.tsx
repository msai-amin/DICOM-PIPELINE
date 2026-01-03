import { Activity, Cpu, Clock, Database } from 'lucide-react'
import clsx from 'clsx'

interface MetricsViewerProps {
  className?: string
}

export function MetricsViewer({ className }: MetricsViewerProps) {
  // Mock real-time metrics
  const systemMetrics = {
    cpuUsage: 45,
    memoryUsage: 62,
    gpuUsage: 78,
    inferenceQueue: 3,
  }

  const recentInferences = [
    { id: 'inf-001', timestamp: '14:32:15', duration: 42, status: 'success' },
    { id: 'inf-002', timestamp: '14:31:58', duration: 38, status: 'success' },
    { id: 'inf-003', timestamp: '14:31:42', duration: 51, status: 'success' },
    { id: 'inf-004', timestamp: '14:31:25', duration: 45, status: 'success' },
    { id: 'inf-005', timestamp: '14:31:08', duration: 156, status: 'error' },
  ]

  return (
    <div className={clsx('card p-6', className)}>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h3 className="text-lg font-semibold text-white">System Metrics</h3>
          <p className="text-sm text-gray-400">Real-time pipeline monitoring</p>
        </div>
        <div className="flex items-center gap-2">
          <div className="w-2 h-2 rounded-full bg-green-400 animate-pulse" />
          <span className="text-sm text-gray-400">Live</span>
        </div>
      </div>

      {/* Resource Usage */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
        <div className="bg-med-dark-700 rounded-lg p-4">
          <div className="flex items-center gap-2 text-gray-400 mb-2">
            <Cpu className="w-4 h-4" />
            <span className="text-sm">CPU</span>
          </div>
          <div className="text-2xl font-bold text-white mb-2">{systemMetrics.cpuUsage}%</div>
          <div className="h-2 bg-med-dark-600 rounded-full">
            <div
              className={clsx(
                'h-full rounded-full transition-all',
                systemMetrics.cpuUsage > 80 ? 'bg-red-500' : 'bg-med-accent-blue'
              )}
              style={{ width: `${systemMetrics.cpuUsage}%` }}
            />
          </div>
        </div>

        <div className="bg-med-dark-700 rounded-lg p-4">
          <div className="flex items-center gap-2 text-gray-400 mb-2">
            <Database className="w-4 h-4" />
            <span className="text-sm">Memory</span>
          </div>
          <div className="text-2xl font-bold text-white mb-2">{systemMetrics.memoryUsage}%</div>
          <div className="h-2 bg-med-dark-600 rounded-full">
            <div
              className={clsx(
                'h-full rounded-full transition-all',
                systemMetrics.memoryUsage > 80 ? 'bg-red-500' : 'bg-med-accent-green'
              )}
              style={{ width: `${systemMetrics.memoryUsage}%` }}
            />
          </div>
        </div>

        <div className="bg-med-dark-700 rounded-lg p-4">
          <div className="flex items-center gap-2 text-gray-400 mb-2">
            <Activity className="w-4 h-4" />
            <span className="text-sm">GPU</span>
          </div>
          <div className="text-2xl font-bold text-white mb-2">{systemMetrics.gpuUsage}%</div>
          <div className="h-2 bg-med-dark-600 rounded-full">
            <div
              className={clsx(
                'h-full rounded-full transition-all',
                systemMetrics.gpuUsage > 90 ? 'bg-red-500' : 'bg-purple-500'
              )}
              style={{ width: `${systemMetrics.gpuUsage}%` }}
            />
          </div>
        </div>

        <div className="bg-med-dark-700 rounded-lg p-4">
          <div className="flex items-center gap-2 text-gray-400 mb-2">
            <Clock className="w-4 h-4" />
            <span className="text-sm">Queue</span>
          </div>
          <div className="text-2xl font-bold text-white mb-2">{systemMetrics.inferenceQueue}</div>
          <div className="text-sm text-gray-400">pending requests</div>
        </div>
      </div>

      {/* Recent Inferences */}
      <div>
        <h4 className="text-sm font-medium text-gray-300 mb-3">Recent Inferences</h4>
        <div className="bg-med-dark-700 rounded-lg overflow-hidden">
          <table className="w-full text-sm">
            <thead>
              <tr className="bg-med-dark-600">
                <th className="text-left px-4 py-2 text-gray-400">ID</th>
                <th className="text-left px-4 py-2 text-gray-400">Time</th>
                <th className="text-right px-4 py-2 text-gray-400">Duration</th>
                <th className="text-right px-4 py-2 text-gray-400">Status</th>
              </tr>
            </thead>
            <tbody>
              {recentInferences.map((inf) => (
                <tr key={inf.id} className="border-t border-gray-600">
                  <td className="px-4 py-2 font-mono text-gray-300">{inf.id}</td>
                  <td className="px-4 py-2 text-gray-400">{inf.timestamp}</td>
                  <td className="px-4 py-2 text-right">
                    <span className={inf.duration > 100 ? 'text-amber-400' : 'text-white'}>
                      {inf.duration}ms
                    </span>
                  </td>
                  <td className="px-4 py-2 text-right">
                    <span
                      className={clsx(
                        'px-2 py-0.5 rounded text-xs',
                        inf.status === 'success'
                          ? 'bg-green-500/20 text-green-400'
                          : 'bg-red-500/20 text-red-400'
                      )}
                    >
                      {inf.status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

