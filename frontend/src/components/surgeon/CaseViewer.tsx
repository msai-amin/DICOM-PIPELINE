import { useState } from 'react'
import { Upload, FolderOpen, Play, Loader2 } from 'lucide-react'
import { useDropzone } from 'react-dropzone'
import clsx from 'clsx'
import { useAnalyzeDicom } from '../../hooks/useAnalysis'
import { useStore } from '../../hooks/useStore'

interface CaseViewerProps {
  className?: string
}

export function CaseViewer({ className }: CaseViewerProps) {
  const [dicomPath, setDicomPath] = useState('')
  const [mockMode, setMockMode] = useState(true)
  const { mutate: analyze, isPending } = useAnalyzeDicom()
  const setSelectedDicomPath = useStore((state) => state.setSelectedDicomPath)

  const handleAnalyze = () => {
    if (!dicomPath.trim()) return
    setSelectedDicomPath(dicomPath)
    analyze({ dicomPath, mockMode })
  }

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    accept: {
      'application/dicom': ['.dcm', '.DCM'],
    },
    multiple: false,
    onDrop: (files) => {
      if (files.length > 0) {
        // In a real implementation, this would upload the file
        // For now, we'll use the file path
        setDicomPath(`/app/data/${files[0].name}`)
      }
    },
  })

  // Sample DICOM paths for quick testing
  const samplePaths = [
    '/app/data/5pdtsefscor.MR.intraarticular.5.1.2017.07.11.13.59.49.544.78271718.dcm',
    '/app/data/5pdtsefscor.MR.intraarticular.5.10.2017.07.11.13.59.49.544.78271817.dcm',
    '/app/data/5pdtsefscor.MR.intraarticular.5.15.2017.07.11.13.59.49.544.78271872.dcm',
  ]

  return (
    <div className={clsx('card p-6', className)}>
      <h3 className="text-lg font-semibold text-white mb-4">Load DICOM Case</h3>

      {/* Dropzone */}
      <div
        {...getRootProps()}
        className={clsx(
          'border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors mb-4',
          isDragActive
            ? 'border-med-accent-blue bg-blue-500/10'
            : 'border-gray-600 hover:border-gray-500'
        )}
      >
        <input {...getInputProps()} />
        <Upload className="w-10 h-10 mx-auto mb-3 text-gray-400" />
        <p className="text-gray-300">
          {isDragActive ? 'Drop DICOM file here' : 'Drag & drop DICOM file or click to browse'}
        </p>
        <p className="text-sm text-gray-500 mt-1">Supports .dcm files</p>
      </div>

      {/* Manual Path Input */}
      <div className="mb-4">
        <label className="block text-sm font-medium text-gray-300 mb-2">
          Or enter DICOM path:
        </label>
        <div className="flex gap-2">
          <input
            type="text"
            value={dicomPath}
            onChange={(e) => setDicomPath(e.target.value)}
            placeholder="/app/data/example.dcm"
            className="flex-1 px-4 py-2 bg-med-dark-700 border border-gray-600 rounded-lg text-white placeholder-gray-500 focus:border-med-accent-blue focus:outline-none"
          />
          <button
            onClick={handleAnalyze}
            disabled={!dicomPath.trim() || isPending}
            className={clsx(
              'btn-primary flex items-center gap-2',
              (!dicomPath.trim() || isPending) && 'opacity-50 cursor-not-allowed'
            )}
          >
            {isPending ? (
              <Loader2 className="w-5 h-5 animate-spin" />
            ) : (
              <Play className="w-5 h-5" />
            )}
            Analyze
          </button>
        </div>
      </div>

      {/* Mock Mode Toggle */}
      <div className="flex items-center gap-3 mb-4">
        <label className="relative inline-flex items-center cursor-pointer">
          <input
            type="checkbox"
            checked={mockMode}
            onChange={(e) => setMockMode(e.target.checked)}
            className="sr-only peer"
          />
          <div className="w-11 h-6 bg-gray-600 peer-focus:outline-none peer-focus:ring-2 peer-focus:ring-med-accent-blue rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-med-accent-blue" />
        </label>
        <span className="text-sm text-gray-300">Mock Mode (no GPU required)</span>
      </div>

      {/* Quick Select */}
      <div className="border-t border-gray-700 pt-4">
        <p className="text-sm text-gray-400 mb-2 flex items-center gap-2">
          <FolderOpen className="w-4 h-4" />
          Quick Select (Sample Cases):
        </p>
        <div className="space-y-2">
          {samplePaths.map((path, i) => (
            <button
              key={i}
              onClick={() => {
                setDicomPath(path)
                setSelectedDicomPath(path)
                analyze({ dicomPath: path, mockMode })
              }}
              disabled={isPending}
              className="w-full text-left px-3 py-2 bg-med-dark-700 hover:bg-med-dark-600 rounded-lg text-sm text-gray-300 truncate transition-colors"
            >
              {path.split('/').pop()}
            </button>
          ))}
        </div>
      </div>
    </div>
  )
}

