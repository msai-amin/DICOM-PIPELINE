import { useState } from 'react'
import { Play, CheckCircle, XCircle, Clock } from 'lucide-react'
import clsx from 'clsx'
import type { TestRun } from '../../types'

interface TestRunnerProps {
  className?: string
}

// Mock test runs
const mockTestRuns: TestRun[] = [
  {
    id: 'run-001',
    model_id: 'model-003',
    status: 'running',
    progress: 65,
    total_samples: 100,
    completed_samples: 65,
    started_at: new Date().toISOString(),
  },
  {
    id: 'run-002',
    model_id: 'model-001',
    status: 'completed',
    progress: 100,
    total_samples: 150,
    completed_samples: 150,
    started_at: new Date(Date.now() - 3600000).toISOString(),
    completed_at: new Date(Date.now() - 3000000).toISOString(),
    results: {
      model_id: 'model-001',
      dataset_name: 'validation_set_v2',
      metrics: { dice_score: 0.92, iou: 0.87, accuracy: 0.94, inference_time_ms: 45 },
      samples_evaluated: 150,
      failed_samples: 2,
      created_at: new Date(Date.now() - 3000000).toISOString(),
    },
  },
  {
    id: 'run-003',
    model_id: 'model-002',
    status: 'failed',
    progress: 45,
    total_samples: 100,
    completed_samples: 45,
    started_at: new Date(Date.now() - 7200000).toISOString(),
    completed_at: new Date(Date.now() - 6800000).toISOString(),
  },
]

export function TestRunner({ className }: TestRunnerProps) {
  const [testRuns, setTestRuns] = useState(mockTestRuns)
  const [selectedDataset, setSelectedDataset] = useState('validation_set_v2')
  const [selectedModel, setSelectedModel] = useState('model-003')

  const handleStartTest = () => {
    const newRun: TestRun = {
      id: `run-${Date.now()}`,
      model_id: selectedModel,
      status: 'pending',
      progress: 0,
      total_samples: 100,
      completed_samples: 0,
      started_at: new Date().toISOString(),
    }
    setTestRuns([newRun, ...testRuns])
    
    // Simulate progress
    let progress = 0
    const interval = setInterval(() => {
      progress += Math.random() * 10
      if (progress >= 100) {
        clearInterval(interval)
        setTestRuns((runs) =>
          runs.map((r) =>
            r.id === newRun.id
              ? {
                  ...r,
                  status: 'completed' as const,
                  progress: 100,
                  completed_samples: r.total_samples,
                  completed_at: new Date().toISOString(),
                  results: {
                    model_id: r.model_id,
                    dataset_name: selectedDataset,
                    metrics: {
                      dice_score: 0.9 + Math.random() * 0.05,
                      iou: 0.85 + Math.random() * 0.05,
                      accuracy: 0.9 + Math.random() * 0.05,
                      inference_time_ms: 40 + Math.random() * 20,
                    },
                    samples_evaluated: r.total_samples,
                    failed_samples: Math.floor(Math.random() * 5),
                    created_at: new Date().toISOString(),
                  },
                }
              : r
          )
        )
      } else {
        setTestRuns((runs) =>
          runs.map((r) =>
            r.id === newRun.id
              ? {
                  ...r,
                  status: 'running' as const,
                  progress: Math.min(progress, 99),
                  completed_samples: Math.floor((progress / 100) * r.total_samples),
                }
              : r
          )
        )
      }
    }, 500)
  }

  const getStatusIcon = (status: TestRun['status']) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="w-5 h-5 text-green-400" />
      case 'failed':
        return <XCircle className="w-5 h-5 text-red-400" />
      case 'running':
        return <Clock className="w-5 h-5 text-blue-400 animate-pulse" />
      default:
        return <Clock className="w-5 h-5 text-gray-400" />
    }
  }

  return (
    <div className={clsx('card p-6', className)}>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h3 className="text-lg font-semibold text-white">Test Runner</h3>
          <p className="text-sm text-gray-400">Run validation tests on model versions</p>
        </div>
      </div>

      {/* New Test Form */}
      <div className="bg-med-dark-700 rounded-lg p-4 mb-6">
        <h4 className="text-sm font-medium text-gray-300 mb-3">Start New Test</h4>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="block text-xs text-gray-400 mb-1">Model</label>
            <select
              value={selectedModel}
              onChange={(e) => setSelectedModel(e.target.value)}
              className="w-full px-3 py-2 bg-med-dark-600 border border-gray-600 rounded-lg text-white text-sm focus:border-med-accent-blue focus:outline-none"
            >
              <option value="model-001">U-Net v1.2.0 (Active)</option>
              <option value="model-002">U-Net v1.1.0</option>
              <option value="model-003">U-Net v1.3.0-beta</option>
            </select>
          </div>
          <div>
            <label className="block text-xs text-gray-400 mb-1">Dataset</label>
            <select
              value={selectedDataset}
              onChange={(e) => setSelectedDataset(e.target.value)}
              className="w-full px-3 py-2 bg-med-dark-600 border border-gray-600 rounded-lg text-white text-sm focus:border-med-accent-blue focus:outline-none"
            >
              <option value="validation_set_v2">Validation Set v2 (150 samples)</option>
              <option value="test_set">Test Set (100 samples)</option>
              <option value="edge_cases">Edge Cases (50 samples)</option>
            </select>
          </div>
          <div className="flex items-end">
            <button onClick={handleStartTest} className="btn-primary flex items-center gap-2 w-full justify-center">
              <Play className="w-4 h-4" />
              Run Test
            </button>
          </div>
        </div>
      </div>

      {/* Test Runs List */}
      <div className="space-y-3">
        {testRuns.map((run) => (
          <div key={run.id} className="bg-med-dark-700 rounded-lg p-4 border border-gray-600">
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center gap-3">
                {getStatusIcon(run.status)}
                <div>
                  <span className="text-white font-medium">{run.model_id}</span>
                  <span className="text-gray-500 text-sm ml-2">
                    {run.results?.dataset_name || selectedDataset}
                  </span>
                </div>
              </div>
              <span
                className={clsx(
                  'px-2 py-1 rounded text-xs font-medium',
                  run.status === 'completed' && 'bg-green-500/20 text-green-400',
                  run.status === 'failed' && 'bg-red-500/20 text-red-400',
                  run.status === 'running' && 'bg-blue-500/20 text-blue-400',
                  run.status === 'pending' && 'bg-gray-500/20 text-gray-400'
                )}
              >
                {run.status.toUpperCase()}
              </span>
            </div>

            {/* Progress Bar */}
            <div className="mb-3">
              <div className="flex justify-between text-sm mb-1">
                <span className="text-gray-400">
                  {run.completed_samples} / {run.total_samples} samples
                </span>
                <span className="text-white">{Math.round(run.progress)}%</span>
              </div>
              <div className="h-2 bg-med-dark-600 rounded-full overflow-hidden">
                <div
                  className={clsx(
                    'h-full rounded-full transition-all duration-300',
                    run.status === 'completed' && 'bg-green-500',
                    run.status === 'failed' && 'bg-red-500',
                    run.status === 'running' && 'bg-blue-500',
                    run.status === 'pending' && 'bg-gray-500'
                  )}
                  style={{ width: `${run.progress}%` }}
                />
              </div>
            </div>

            {/* Results */}
            {run.results && (
              <div className="grid grid-cols-4 gap-4 text-sm bg-med-dark-600 rounded-lg p-3">
                <div>
                  <span className="text-gray-400 block">Dice</span>
                  <span className="text-med-accent-green font-medium">
                    {(run.results.metrics.dice_score * 100).toFixed(1)}%
                  </span>
                </div>
                <div>
                  <span className="text-gray-400 block">IoU</span>
                  <span className="text-white">
                    {(run.results.metrics.iou * 100).toFixed(1)}%
                  </span>
                </div>
                <div>
                  <span className="text-gray-400 block">Accuracy</span>
                  <span className="text-white">
                    {(run.results.metrics.accuracy * 100).toFixed(1)}%
                  </span>
                </div>
                <div>
                  <span className="text-gray-400 block">Failed</span>
                  <span className={run.results.failed_samples > 0 ? 'text-amber-400' : 'text-white'}>
                    {run.results.failed_samples}
                  </span>
                </div>
              </div>
            )}

            <div className="text-xs text-gray-500 mt-2">
              Started: {new Date(run.started_at).toLocaleString()}
              {run.completed_at && ` | Completed: ${new Date(run.completed_at).toLocaleString()}`}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

