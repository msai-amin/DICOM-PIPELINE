import { useRef, useEffect, useState } from 'react'
import { ZoomIn, ZoomOut, RotateCcw } from 'lucide-react'
import clsx from 'clsx'
import type { LandmarkPoint } from '../../types'

interface DicomViewerProps {
  imageUrl?: string
  landmarks?: LandmarkPoint[]
  pixelSpacing?: [number, number]
  onLandmarkClick?: (landmark: LandmarkPoint) => void
  className?: string
}

export function DicomViewer({
  imageUrl,
  landmarks = [],
  pixelSpacing,
  onLandmarkClick: _onLandmarkClick,
  className,
}: DicomViewerProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null)
  const containerRef = useRef<HTMLDivElement>(null)
  const [zoom, setZoom] = useState(1)
  const [pan, setPan] = useState({ x: 0, y: 0 })
  const [isDragging, setIsDragging] = useState(false)
  const [dragStart, setDragStart] = useState({ x: 0, y: 0 })
  const [imageSize, setImageSize] = useState({ width: 0, height: 0 })
  const [loadedImage, setLoadedImage] = useState<HTMLImageElement | null>(null)

  // Load image when URL changes
  useEffect(() => {
    if (!imageUrl) {
      setLoadedImage(null)
      return
    }

    console.log('Loading DICOM image from:', imageUrl)
    const img = new Image()
    
    img.onload = () => {
      console.log('Image loaded successfully:', img.width, 'x', img.height)
      setImageSize({ width: img.width, height: img.height })
      setLoadedImage(img)
    }
    
    img.onerror = (error) => {
      console.error('Failed to load DICOM image:', imageUrl, error)
      setLoadedImage(null)
    }
    
    img.src = imageUrl
  }, [imageUrl])

  // Draw image and landmarks
  useEffect(() => {
    const canvas = canvasRef.current
    const ctx = canvas?.getContext('2d')
    if (!canvas || !ctx) return

    // Clear canvas
    ctx.fillStyle = '#0a0f1a'
    ctx.fillRect(0, 0, canvas.width, canvas.height)

    if (!loadedImage) {
      if (!imageUrl) {
        // Draw placeholder
        ctx.fillStyle = '#374151'
        ctx.font = '16px Inter'
        ctx.textAlign = 'center'
        ctx.fillText('No DICOM image loaded', canvas.width / 2, canvas.height / 2)
      } else {
        // Loading state
        ctx.fillStyle = '#6b7280'
        ctx.font = '14px Inter'
        ctx.textAlign = 'center'
        ctx.fillText('Loading image...', canvas.width / 2, canvas.height / 2)
      }
      return
    }

    // Clear canvas
    ctx.fillStyle = '#0a0f1a'
    ctx.fillRect(0, 0, canvas.width, canvas.height)
    
    // Apply transformations
    ctx.save()
    ctx.translate(canvas.width / 2 + pan.x, canvas.height / 2 + pan.y)
    ctx.scale(zoom, zoom)
    ctx.translate(-loadedImage.width / 2, -loadedImage.height / 2)

    // Draw image
    ctx.drawImage(loadedImage, 0, 0)
    
    // Draw landmarks (in transformed coordinates)
    landmarks.forEach((landmark, index) => {
      const colors = [
        '#3b82f6', '#10b981', '#f59e0b', '#ef4444',
        '#8b5cf6', '#06b6d4', '#ec4899', '#f97316',
      ]
      const color = colors[index % colors.length]

      // Draw landmark circle
      ctx.beginPath()
      ctx.arc(landmark.x, landmark.y, 8, 0, Math.PI * 2)
      ctx.fillStyle = color
      ctx.fill()
      ctx.strokeStyle = '#fff'
      ctx.lineWidth = 2
      ctx.stroke()

      // Draw label
      ctx.fillStyle = '#fff'
      ctx.font = 'bold 12px Inter'
      ctx.textAlign = 'left'
      ctx.fillText(landmark.label || `L${index}`, landmark.x + 12, landmark.y + 4)

      // Draw confidence
      ctx.fillStyle = '#9ca3af'
      ctx.font = '10px Inter'
      ctx.fillText(`${(landmark.confidence * 100).toFixed(0)}%`, landmark.x + 12, landmark.y + 16)
    })

    ctx.restore()
  }, [loadedImage, landmarks, zoom, pan, imageUrl])

  // Handle mouse events for pan
  const handleMouseDown = (e: React.MouseEvent) => {
    setIsDragging(true)
    setDragStart({ x: e.clientX - pan.x, y: e.clientY - pan.y })
  }

  const handleMouseMove = (e: React.MouseEvent) => {
    if (!isDragging) return
    setPan({ x: e.clientX - dragStart.x, y: e.clientY - dragStart.y })
  }

  const handleMouseUp = () => {
    setIsDragging(false)
  }

  const handleZoomIn = () => setZoom((z) => Math.min(z * 1.2, 5))
  const handleZoomOut = () => setZoom((z) => Math.max(z / 1.2, 0.2))
  const handleReset = () => {
    setZoom(1)
    setPan({ x: 0, y: 0 })
  }

  return (
    <div className={clsx('card p-4', className)}>
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold text-white">DICOM Viewer</h3>
        <div className="flex items-center gap-2">
          <button
            onClick={handleZoomIn}
            className="p-2 rounded-lg bg-med-dark-700 hover:bg-med-dark-600 text-gray-300 hover:text-white transition-colors"
            title="Zoom In"
          >
            <ZoomIn className="w-5 h-5" />
          </button>
          <button
            onClick={handleZoomOut}
            className="p-2 rounded-lg bg-med-dark-700 hover:bg-med-dark-600 text-gray-300 hover:text-white transition-colors"
            title="Zoom Out"
          >
            <ZoomOut className="w-5 h-5" />
          </button>
          <button
            onClick={handleReset}
            className="p-2 rounded-lg bg-med-dark-700 hover:bg-med-dark-600 text-gray-300 hover:text-white transition-colors"
            title="Reset View"
          >
            <RotateCcw className="w-5 h-5" />
          </button>
          <div className="text-sm text-gray-400 ml-2">
            {Math.round(zoom * 100)}%
          </div>
        </div>
      </div>

      <div
        ref={containerRef}
        className="relative bg-med-dark-900 rounded-lg overflow-hidden cursor-move"
        style={{ height: '500px' }}
        onMouseDown={handleMouseDown}
        onMouseMove={handleMouseMove}
        onMouseUp={handleMouseUp}
        onMouseLeave={handleMouseUp}
      >
        <canvas
          ref={canvasRef}
          width={800}
          height={500}
          className="w-full h-full"
        />
        
        {/* Image info overlay */}
        {imageSize.width > 0 && (
          <div className="absolute bottom-4 left-4 bg-med-dark-800/90 px-3 py-2 rounded-lg text-sm">
            <div className="text-gray-400">
              Size: {imageSize.width} x {imageSize.height}
            </div>
            {pixelSpacing && (
              <div className="text-gray-400">
                Spacing: {pixelSpacing[0].toFixed(2)} x {pixelSpacing[1].toFixed(2)} mm
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}

