import { useState } from 'react'
import { DicomViewer } from '../components/shared/DicomViewer'
import { MeasurementOverlay } from '../components/shared/MeasurementOverlay'
import { ThreeDRenderer } from '../components/shared/ThreeDRenderer'
import { CaseViewer } from '../components/surgeon/CaseViewer'
import { MeasurementPanel } from '../components/surgeon/MeasurementPanel'
import { useStore } from '../hooks/useStore'
import { getDicomImageUrl } from '../services/api'
import { Loader2, AlertCircle, Image, Boxes } from 'lucide-react'
import clsx from 'clsx'

// Helper to generate mesh data from measurement result
function generateMeshData(_result: any) {
  // For now, return undefined to use placeholder
  // In production, this would call the 3D reconstruction API
  return undefined
}

type ViewMode = '2d' | '3d'

export function SurgeonDashboard() {
  const currentResult = useStore((state) => state.currentResult)
  const isLoading = useStore((state) => state.isLoading)
  const selectedDicomPath = useStore((state) => state.selectedDicomPath)
  const [viewMode, setViewMode] = useState<ViewMode>('2d')

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Surgeon Dashboard</h1>
          <p className="text-gray-400 mt-1">
            Analyze hip radiographs and view surgical measurements
          </p>
        </div>
        <div className="flex items-center gap-4">
          {/* View Mode Toggle */}
          <div className="flex items-center bg-med-dark-800 rounded-lg p-1">
            <button
              onClick={() => setViewMode('2d')}
              className={clsx(
                'flex items-center gap-2 px-4 py-2 rounded-md transition-colors',
                viewMode === '2d'
                  ? 'bg-med-accent-blue text-white'
                  : 'text-gray-400 hover:text-white'
              )}
            >
              <Image className="w-4 h-4" />
              2D View
            </button>
            <button
              onClick={() => setViewMode('3d')}
              className={clsx(
                'flex items-center gap-2 px-4 py-2 rounded-md transition-colors',
                viewMode === '3d'
                  ? 'bg-med-accent-blue text-white'
                  : 'text-gray-400 hover:text-white'
              )}
            >
              <Boxes className="w-4 h-4" />
              3D View
            </button>
          </div>
          
          {selectedDicomPath && (
            <div className="text-sm text-gray-400 bg-med-dark-800 px-4 py-2 rounded-lg">
              Current: <span className="text-white font-mono">{selectedDicomPath.split('/').pop()}</span>
            </div>
          )}
        </div>
      </div>

      {/* Loading Overlay */}
      {isLoading && (
        <div className="fixed inset-0 bg-med-dark-900/80 flex items-center justify-center z-50">
          <div className="card p-8 text-center">
            <Loader2 className="w-12 h-12 mx-auto mb-4 text-med-accent-blue animate-spin" />
            <p className="text-white text-lg font-medium">Analyzing DICOM...</p>
            <p className="text-gray-400 text-sm mt-1">Running segmentation and landmark detection</p>
          </div>
        </div>
      )}

      {/* Main Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column - Case Selection */}
        <div className="lg:col-span-1 space-y-6">
          <CaseViewer />
          <MeasurementOverlay result={currentResult} />
        </div>

        {/* Right Column - Viewer and Details */}
        <div className="lg:col-span-2 space-y-6">
          {viewMode === '2d' ? (
            <DicomViewer
              imageUrl={selectedDicomPath ? (() => {
                const url = getDicomImageUrl(selectedDicomPath)
                console.log('Generated image URL:', url, 'for path:', selectedDicomPath)
                return url
              })() : undefined}
              landmarks={currentResult?.landmarks || []}
              pixelSpacing={currentResult?.processing_info?.pixel_spacing}
            />
          ) : (
            <ThreeDRenderer meshData={currentResult ? generateMeshData(currentResult) : undefined} />
          )}
          
          {currentResult && (
            <MeasurementPanel result={currentResult} />
          )}

          {!currentResult && !isLoading && (
            <div className="card p-12 text-center">
              <AlertCircle className="w-16 h-16 mx-auto mb-4 text-gray-500" />
              <h3 className="text-xl font-semibold text-white mb-2">No Analysis Results</h3>
              <p className="text-gray-400 max-w-md mx-auto">
                Select a DICOM file from the left panel and click "Analyze" to view surgical measurements
                and landmark detection results.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

