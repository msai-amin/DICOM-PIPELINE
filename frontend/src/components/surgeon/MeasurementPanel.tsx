import { FileText, Download, Share2, Clock } from 'lucide-react'
import clsx from 'clsx'
import type { MeasurementResult } from '../../types'

interface MeasurementPanelProps {
  result: MeasurementResult | null
  className?: string
}

export function MeasurementPanel({ result, className }: MeasurementPanelProps) {
  const handleExportPDF = () => {
    // In production, this would generate a PDF report
    console.log('Exporting PDF report...')
    alert('PDF export functionality coming soon!')
  }

  const handleShare = () => {
    // In production, this would share the case
    console.log('Sharing case...')
    alert('Share functionality coming soon!')
  }

  if (!result) {
    return null
  }

  return (
    <div className={clsx('card p-6', className)}>
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-lg font-semibold text-white">Case Report</h3>
        <div className="flex items-center gap-2">
          <button
            onClick={handleExportPDF}
            className="btn-secondary flex items-center gap-2 text-sm"
          >
            <Download className="w-4 h-4" />
            Export PDF
          </button>
          <button
            onClick={handleShare}
            className="btn-secondary flex items-center gap-2 text-sm"
          >
            <Share2 className="w-4 h-4" />
            Share
          </button>
        </div>
      </div>

      {/* DICOM Metadata */}
      <div className="mb-6">
        <h4 className="text-sm font-medium text-gray-300 mb-3 flex items-center gap-2">
          <FileText className="w-4 h-4" />
          Study Information
        </h4>
        <div className="bg-med-dark-700 rounded-lg p-4 space-y-2 text-sm">
          <div className="flex justify-between">
            <span className="text-gray-400">Modality</span>
            <span className="text-white font-medium">
              {result.dicom_metadata.Modality as string || 'N/A'}
            </span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-400">Manufacturer</span>
            <span className="text-white">
              {result.dicom_metadata.Manufacturer as string || 'N/A'}
            </span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-400">Image Size</span>
            <span className="text-white">
              {result.dicom_metadata.Rows as string} x {result.dicom_metadata.Columns as string}
            </span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-400">Pixel Spacing</span>
            <span className="text-white font-mono">
              {result.processing_info.pixel_spacing[0].toFixed(2)} x{' '}
              {result.processing_info.pixel_spacing[1].toFixed(2)} mm
            </span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-400">Study Date</span>
            <span className="text-white">
              {result.dicom_metadata.StudyDate as string || 'N/A'}
            </span>
          </div>
        </div>
      </div>

      {/* Processing Info */}
      <div className="mb-6">
        <h4 className="text-sm font-medium text-gray-300 mb-3 flex items-center gap-2">
          <Clock className="w-4 h-4" />
          Processing Information
        </h4>
        <div className="bg-med-dark-700 rounded-lg p-4 space-y-2 text-sm">
          <div className="flex justify-between">
            <span className="text-gray-400">Request ID</span>
            <span className="text-white font-mono text-xs">
              {result.processing_info.request_id.slice(0, 8)}...
            </span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-400">Mode</span>
            <span className={clsx(
              'px-2 py-0.5 rounded text-xs font-medium',
              result.processing_info.mock_mode
                ? 'bg-amber-500/20 text-amber-400'
                : 'bg-green-500/20 text-green-400'
            )}>
              {result.processing_info.mock_mode ? 'Mock' : 'Production'}
            </span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-400">Timestamp</span>
            <span className="text-white">
              {new Date(result.timestamp).toLocaleString()}
            </span>
          </div>
        </div>
      </div>

      {/* Landmark Details */}
      <div>
        <h4 className="text-sm font-medium text-gray-300 mb-3">
          Landmark Coordinates (mm)
        </h4>
        <div className="bg-med-dark-700 rounded-lg overflow-hidden">
          <table className="w-full text-sm">
            <thead>
              <tr className="bg-med-dark-600">
                <th className="text-left px-4 py-2 text-gray-400">Label</th>
                <th className="text-right px-4 py-2 text-gray-400">X (mm)</th>
                <th className="text-right px-4 py-2 text-gray-400">Y (mm)</th>
                <th className="text-right px-4 py-2 text-gray-400">Conf.</th>
              </tr>
            </thead>
            <tbody>
              {result.landmarks.map((landmark, i) => (
                <tr key={i} className="border-t border-gray-600">
                  <td className="px-4 py-2 text-white">{landmark.label}</td>
                  <td className="px-4 py-2 text-right font-mono text-gray-300">
                    {landmark.x_mm.toFixed(2)}
                  </td>
                  <td className="px-4 py-2 text-right font-mono text-gray-300">
                    {landmark.y_mm.toFixed(2)}
                  </td>
                  <td className="px-4 py-2 text-right">
                    <span className={clsx(
                      'px-2 py-0.5 rounded text-xs',
                      landmark.confidence > 0.9
                        ? 'bg-green-500/20 text-green-400'
                        : landmark.confidence > 0.8
                        ? 'bg-amber-500/20 text-amber-400'
                        : 'bg-red-500/20 text-red-400'
                    )}>
                      {(landmark.confidence * 100).toFixed(0)}%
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

