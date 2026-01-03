import { Ruler, Compass, Target, TrendingUp } from 'lucide-react'
import clsx from 'clsx'
import type { MeasurementResult } from '../../types'

interface MeasurementOverlayProps {
  result: MeasurementResult | null
  className?: string
}

interface MeasurementCardProps {
  icon: React.ReactNode
  label: string
  value: string
  unit: string
  color: string
}

function MeasurementCard({ icon, label, value, unit, color }: MeasurementCardProps) {
  return (
    <div className="bg-med-dark-700 rounded-lg p-4 border border-gray-600">
      <div className="flex items-center gap-2 mb-2">
        <div className={clsx('p-2 rounded-lg', color)}>
          {icon}
        </div>
        <span className="text-gray-400 text-sm">{label}</span>
      </div>
      <div className="flex items-baseline gap-1">
        <span className="measurement-display">{value}</span>
        <span className="text-gray-400 text-sm">{unit}</span>
      </div>
    </div>
  )
}

export function MeasurementOverlay({ result, className }: MeasurementOverlayProps) {
  if (!result) {
    return (
      <div className={clsx('card p-6', className)}>
        <h3 className="text-lg font-semibold text-white mb-4">Measurements</h3>
        <div className="text-center text-gray-400 py-8">
          <Target className="w-12 h-12 mx-auto mb-3 opacity-50" />
          <p>No measurements available</p>
          <p className="text-sm">Analyze a DICOM image to see results</p>
        </div>
      </div>
    )
  }

  const measurements = result.physical_measurements

  return (
    <div className={clsx('card p-6', className)}>
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-lg font-semibold text-white">Surgical Measurements</h3>
        <div className="flex items-center gap-2">
          <div className="w-2 h-2 rounded-full bg-med-accent-green animate-pulse" />
          <span className="text-sm text-gray-400">Live</span>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
        <MeasurementCard
          icon={<Compass className="w-5 h-5 text-blue-400" />}
          label="Acetabular Angle"
          value={measurements.acetabular_angle_degrees?.toFixed(1) || '—'}
          unit="°"
          color="bg-blue-500/20"
        />
        <MeasurementCard
          icon={<Compass className="w-5 h-5 text-green-400" />}
          label="Transischial Angle"
          value={measurements.transischial_angle_degrees?.toFixed(1) || '—'}
          unit="°"
          color="bg-green-500/20"
        />
        <MeasurementCard
          icon={<Ruler className="w-5 h-5 text-amber-400" />}
          label="Ischial Distance"
          value={measurements.ischial_distance_mm?.toFixed(1) || '—'}
          unit="mm"
          color="bg-amber-500/20"
        />
        <MeasurementCard
          icon={<TrendingUp className="w-5 h-5 text-purple-400" />}
          label="Confidence"
          value={(result.confidence * 100).toFixed(0)}
          unit="%"
          color="bg-purple-500/20"
        />
      </div>

      {/* Landmarks Summary */}
      <div className="border-t border-gray-700 pt-4">
        <h4 className="text-sm font-medium text-gray-300 mb-3">Detected Landmarks</h4>
        <div className="grid grid-cols-2 gap-2">
          {result.landmarks.slice(0, 6).map((landmark, i) => (
            <div
              key={i}
              className="flex items-center justify-between bg-med-dark-700 rounded px-3 py-2 text-sm"
            >
              <span className="text-gray-400">{landmark.label}</span>
              <span className="text-white font-mono">
                ({landmark.x_mm.toFixed(1)}, {landmark.y_mm.toFixed(1)})
              </span>
            </div>
          ))}
        </div>
      </div>

      {/* Quality Metrics */}
      <div className="border-t border-gray-700 pt-4 mt-4">
        <h4 className="text-sm font-medium text-gray-300 mb-3">Quality Metrics</h4>
        <div className="flex items-center gap-4">
          <div className="flex-1">
            <div className="flex justify-between text-sm mb-1">
              <span className="text-gray-400">Dice Score</span>
              <span className="text-white">{(result.dice_score * 100).toFixed(1)}%</span>
            </div>
            <div className="h-2 bg-med-dark-700 rounded-full overflow-hidden">
              <div
                className="h-full bg-med-accent-green rounded-full transition-all duration-500"
                style={{ width: `${result.dice_score * 100}%` }}
              />
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

