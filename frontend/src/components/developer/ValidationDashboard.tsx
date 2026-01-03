import { BarChart3, TrendingUp, TrendingDown, Activity } from 'lucide-react'
import clsx from 'clsx'

interface ValidationDashboardProps {
  className?: string
}

interface MetricCardProps {
  label: string
  value: string
  change: number
  trend: 'up' | 'down' | 'neutral'
}

function MetricCard({ label, value, change, trend }: MetricCardProps) {
  return (
    <div className="bg-med-dark-700 rounded-lg p-4 border border-gray-600">
      <div className="text-sm text-gray-400 mb-1">{label}</div>
      <div className="flex items-end justify-between">
        <span className="text-2xl font-bold text-white">{value}</span>
        <div
          className={clsx(
            'flex items-center gap-1 text-sm',
            trend === 'up' && 'text-green-400',
            trend === 'down' && 'text-red-400',
            trend === 'neutral' && 'text-gray-400'
          )}
        >
          {trend === 'up' && <TrendingUp className="w-4 h-4" />}
          {trend === 'down' && <TrendingDown className="w-4 h-4" />}
          {trend === 'neutral' && <Activity className="w-4 h-4" />}
          {change > 0 ? '+' : ''}{change.toFixed(1)}%
        </div>
      </div>
    </div>
  )
}

export function ValidationDashboard({ className }: ValidationDashboardProps) {
  // Mock comparison data between model versions
  const comparisonData = {
    current: { version: '1.2.0', dice: 0.92, iou: 0.87, accuracy: 0.94 },
    beta: { version: '1.3.0-beta', dice: 0.94, iou: 0.90, accuracy: 0.95 },
  }

  return (
    <div className={clsx('card p-6', className)}>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h3 className="text-lg font-semibold text-white">Validation Dashboard</h3>
          <p className="text-sm text-gray-400">Compare model performance metrics</p>
        </div>
        <div className="flex items-center gap-2">
          <select className="px-3 py-2 bg-med-dark-700 border border-gray-600 rounded-lg text-white text-sm">
            <option>Last 7 days</option>
            <option>Last 30 days</option>
            <option>Last 90 days</option>
          </select>
        </div>
      </div>

      {/* Key Metrics */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
        <MetricCard label="Avg Dice Score" value="92.4%" change={2.1} trend="up" />
        <MetricCard label="Avg IoU" value="87.2%" change={1.8} trend="up" />
        <MetricCard label="Test Pass Rate" value="98.5%" change={-0.3} trend="down" />
        <MetricCard label="Inference Speed" value="45ms" change={-5.2} trend="up" />
      </div>

      {/* Version Comparison */}
      <div className="mb-6">
        <h4 className="text-sm font-medium text-gray-300 mb-4 flex items-center gap-2">
          <BarChart3 className="w-4 h-4" />
          Version Comparison
        </h4>
        <div className="bg-med-dark-700 rounded-lg p-4">
          <div className="grid grid-cols-4 gap-4 text-sm mb-4">
            <div></div>
            <div className="text-center text-gray-400">Dice Score</div>
            <div className="text-center text-gray-400">IoU</div>
            <div className="text-center text-gray-400">Accuracy</div>
          </div>

          {/* Current Version */}
          <div className="grid grid-cols-4 gap-4 items-center py-3 border-t border-gray-600">
            <div className="flex items-center gap-2">
              <div className="w-2 h-2 rounded-full bg-med-accent-blue" />
              <span className="text-white font-medium">v{comparisonData.current.version}</span>
              <span className="text-xs bg-green-500/20 text-green-400 px-2 py-0.5 rounded">Active</span>
            </div>
            <div className="text-center">
              <div className="text-white font-medium">{(comparisonData.current.dice * 100).toFixed(1)}%</div>
              <div className="h-2 bg-med-dark-600 rounded-full mt-1">
                <div
                  className="h-full bg-med-accent-blue rounded-full"
                  style={{ width: `${comparisonData.current.dice * 100}%` }}
                />
              </div>
            </div>
            <div className="text-center">
              <div className="text-white font-medium">{(comparisonData.current.iou * 100).toFixed(1)}%</div>
              <div className="h-2 bg-med-dark-600 rounded-full mt-1">
                <div
                  className="h-full bg-med-accent-blue rounded-full"
                  style={{ width: `${comparisonData.current.iou * 100}%` }}
                />
              </div>
            </div>
            <div className="text-center">
              <div className="text-white font-medium">{(comparisonData.current.accuracy * 100).toFixed(1)}%</div>
              <div className="h-2 bg-med-dark-600 rounded-full mt-1">
                <div
                  className="h-full bg-med-accent-blue rounded-full"
                  style={{ width: `${comparisonData.current.accuracy * 100}%` }}
                />
              </div>
            </div>
          </div>

          {/* Beta Version */}
          <div className="grid grid-cols-4 gap-4 items-center py-3 border-t border-gray-600">
            <div className="flex items-center gap-2">
              <div className="w-2 h-2 rounded-full bg-med-accent-amber" />
              <span className="text-white font-medium">v{comparisonData.beta.version}</span>
              <span className="text-xs bg-amber-500/20 text-amber-400 px-2 py-0.5 rounded">Beta</span>
            </div>
            <div className="text-center">
              <div className="text-white font-medium">{(comparisonData.beta.dice * 100).toFixed(1)}%</div>
              <div className="h-2 bg-med-dark-600 rounded-full mt-1">
                <div
                  className="h-full bg-med-accent-amber rounded-full"
                  style={{ width: `${comparisonData.beta.dice * 100}%` }}
                />
              </div>
            </div>
            <div className="text-center">
              <div className="text-white font-medium">{(comparisonData.beta.iou * 100).toFixed(1)}%</div>
              <div className="h-2 bg-med-dark-600 rounded-full mt-1">
                <div
                  className="h-full bg-med-accent-amber rounded-full"
                  style={{ width: `${comparisonData.beta.iou * 100}%` }}
                />
              </div>
            </div>
            <div className="text-center">
              <div className="text-white font-medium">{(comparisonData.beta.accuracy * 100).toFixed(1)}%</div>
              <div className="h-2 bg-med-dark-600 rounded-full mt-1">
                <div
                  className="h-full bg-med-accent-amber rounded-full"
                  style={{ width: `${comparisonData.beta.accuracy * 100}%` }}
                />
              </div>
            </div>
          </div>

          {/* Improvement Summary */}
          <div className="mt-4 p-3 bg-green-500/10 border border-green-500/30 rounded-lg">
            <div className="flex items-center gap-2 text-green-400 text-sm">
              <TrendingUp className="w-4 h-4" />
              <span>
                Beta version shows <strong>+2.2%</strong> Dice score improvement over production
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Recent Test Results */}
      <div>
        <h4 className="text-sm font-medium text-gray-300 mb-4">Recent Test Results</h4>
        <div className="space-y-2">
          {[
            { date: 'Today 14:30', model: 'v1.3.0-beta', dataset: 'validation_set', passed: 148, failed: 2, dice: 0.94 },
            { date: 'Today 10:15', model: 'v1.2.0', dataset: 'edge_cases', passed: 47, failed: 3, dice: 0.89 },
            { date: 'Yesterday', model: 'v1.3.0-beta', dataset: 'test_set', passed: 98, failed: 2, dice: 0.93 },
          ].map((result, i) => (
            <div key={i} className="flex items-center justify-between bg-med-dark-700 rounded-lg px-4 py-3">
              <div className="flex items-center gap-4">
                <span className="text-sm text-gray-500">{result.date}</span>
                <span className="text-white font-medium">{result.model}</span>
                <span className="text-gray-400">{result.dataset}</span>
              </div>
              <div className="flex items-center gap-4 text-sm">
                <span className="text-green-400">{result.passed} passed</span>
                <span className={result.failed > 0 ? 'text-red-400' : 'text-gray-500'}>
                  {result.failed} failed
                </span>
                <span className="text-med-accent-green font-medium">
                  {(result.dice * 100).toFixed(1)}%
                </span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

