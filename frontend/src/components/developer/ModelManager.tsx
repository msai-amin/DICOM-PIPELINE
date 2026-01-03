import { useState } from 'react'
import { Upload, Check, X, Trash2, Play } from 'lucide-react'
import { useDropzone } from 'react-dropzone'
import clsx from 'clsx'
import type { ModelVersion } from '../../types'

interface ModelManagerProps {
  className?: string
}

// Mock data for demo
const mockModels: ModelVersion[] = [
  {
    id: 'model-001',
    name: 'U-Net Segmentation',
    version: '1.2.0',
    created_at: '2024-01-15T10:30:00Z',
    is_active: true,
    metrics: { dice_score: 0.92, iou: 0.87, accuracy: 0.94, inference_time_ms: 45 },
    description: 'Production U-Net model for hip segmentation',
  },
  {
    id: 'model-002',
    name: 'U-Net Segmentation',
    version: '1.1.0',
    created_at: '2024-01-10T14:20:00Z',
    is_active: false,
    metrics: { dice_score: 0.89, iou: 0.84, accuracy: 0.91, inference_time_ms: 52 },
    description: 'Previous stable version',
  },
  {
    id: 'model-003',
    name: 'U-Net Segmentation',
    version: '1.3.0-beta',
    created_at: '2024-01-18T09:15:00Z',
    is_active: false,
    metrics: { dice_score: 0.94, iou: 0.90, accuracy: 0.95, inference_time_ms: 48 },
    description: 'New model with improved architecture - under testing',
  },
]

export function ModelManager({ className }: ModelManagerProps) {
  const [models, setModels] = useState(mockModels)
  const [uploadProgress, setUploadProgress] = useState<number | null>(null)
  const [showUploadDialog, setShowUploadDialog] = useState(false)

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    accept: {
      'application/octet-stream': ['.pt', '.pth', '.onnx'],
    },
    multiple: false,
    onDrop: (files) => {
      if (files.length > 0) {
        // Simulate upload
        setUploadProgress(0)
        const interval = setInterval(() => {
          setUploadProgress((prev) => {
            if (prev === null || prev >= 100) {
              clearInterval(interval)
              setTimeout(() => {
                setUploadProgress(null)
                setShowUploadDialog(false)
              }, 500)
              return 100
            }
            return prev + 10
          })
        }, 200)
      }
    },
  })

  const handleActivate = (modelId: string) => {
    setModels((prev) =>
      prev.map((m) => ({
        ...m,
        is_active: m.id === modelId,
      }))
    )
  }

  const handleDelete = (modelId: string) => {
    if (confirm('Are you sure you want to delete this model?')) {
      setModels((prev) => prev.filter((m) => m.id !== modelId))
    }
  }

  return (
    <div className={clsx('card p-6', className)}>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h3 className="text-lg font-semibold text-white">Model Registry</h3>
          <p className="text-sm text-gray-400">Manage and deploy ML model versions</p>
        </div>
        <button
          onClick={() => setShowUploadDialog(true)}
          className="btn-primary flex items-center gap-2"
        >
          <Upload className="w-4 h-4" />
          Upload Model
        </button>
      </div>

      {/* Upload Dialog */}
      {showUploadDialog && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
          <div className="card p-6 w-full max-w-md">
            <div className="flex items-center justify-between mb-4">
              <h4 className="text-lg font-semibold text-white">Upload New Model</h4>
              <button
                onClick={() => setShowUploadDialog(false)}
                className="text-gray-400 hover:text-white"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <div
              {...getRootProps()}
              className={clsx(
                'border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors',
                isDragActive
                  ? 'border-med-accent-blue bg-blue-500/10'
                  : 'border-gray-600 hover:border-gray-500'
              )}
            >
              <input {...getInputProps()} />
              <Upload className="w-10 h-10 mx-auto mb-3 text-gray-400" />
              <p className="text-gray-300">
                {isDragActive ? 'Drop model file here' : 'Drag & drop model file'}
              </p>
              <p className="text-sm text-gray-500 mt-1">Supports .pt, .pth, .onnx files</p>
            </div>

            {uploadProgress !== null && (
              <div className="mt-4">
                <div className="flex justify-between text-sm mb-1">
                  <span className="text-gray-400">Uploading...</span>
                  <span className="text-white">{uploadProgress}%</span>
                </div>
                <div className="h-2 bg-med-dark-700 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-med-accent-blue rounded-full transition-all duration-200"
                    style={{ width: `${uploadProgress}%` }}
                  />
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Model List */}
      <div className="space-y-3">
        {models.map((model) => (
          <div
            key={model.id}
            className={clsx(
              'bg-med-dark-700 rounded-lg p-4 border transition-colors',
              model.is_active
                ? 'border-med-accent-green'
                : 'border-gray-600 hover:border-gray-500'
            )}
          >
            <div className="flex items-start justify-between">
              <div className="flex-1">
                <div className="flex items-center gap-3">
                  <h4 className="font-medium text-white">{model.name}</h4>
                  <span className="px-2 py-0.5 bg-med-dark-600 rounded text-xs text-gray-300 font-mono">
                    v{model.version}
                  </span>
                  {model.is_active && (
                    <span className="px-2 py-0.5 bg-green-500/20 rounded text-xs text-green-400 flex items-center gap-1">
                      <Check className="w-3 h-3" />
                      Active
                    </span>
                  )}
                </div>
                <p className="text-sm text-gray-400 mt-1">{model.description}</p>

                {/* Metrics */}
                <div className="flex items-center gap-4 mt-3 text-sm">
                  <div>
                    <span className="text-gray-500">Dice: </span>
                    <span className="text-med-accent-green font-medium">
                      {(model.metrics.dice_score * 100).toFixed(1)}%
                    </span>
                  </div>
                  <div>
                    <span className="text-gray-500">IoU: </span>
                    <span className="text-white">
                      {(model.metrics.iou * 100).toFixed(1)}%
                    </span>
                  </div>
                  <div>
                    <span className="text-gray-500">Accuracy: </span>
                    <span className="text-white">
                      {(model.metrics.accuracy * 100).toFixed(1)}%
                    </span>
                  </div>
                  <div>
                    <span className="text-gray-500">Inference: </span>
                    <span className="text-white">{model.metrics.inference_time_ms}ms</span>
                  </div>
                </div>
              </div>

              {/* Actions */}
              <div className="flex items-center gap-2">
                {!model.is_active && (
                  <button
                    onClick={() => handleActivate(model.id)}
                    className="p-2 rounded-lg hover:bg-med-dark-600 text-gray-400 hover:text-green-400 transition-colors"
                    title="Activate Model"
                  >
                    <Play className="w-4 h-4" />
                  </button>
                )}
                <button
                  onClick={() => handleDelete(model.id)}
                  className="p-2 rounded-lg hover:bg-med-dark-600 text-gray-400 hover:text-red-400 transition-colors"
                  title="Delete Model"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            </div>

            <div className="text-xs text-gray-500 mt-3">
              Created: {new Date(model.created_at).toLocaleDateString()}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

