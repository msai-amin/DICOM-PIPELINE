import { useHealthCheck } from '../../hooks/useAnalysis'
import { useServiceWorker } from '../../hooks/useServiceWorker'
import { Circle, Wifi, WifiOff, Download, RefreshCw } from 'lucide-react'

export function StatusBar() {
  const { data: health, isError } = useHealthCheck()
  const { isOffline, isUpdateAvailable, updateServiceWorker, isRegistered } = useServiceWorker()
  
  const isApiOnline = health?.status === 'healthy' && !isError

  return (
    <footer className="bg-med-dark-800 border-t border-gray-700 py-2 px-4">
      <div className="container mx-auto flex items-center justify-between text-sm">
        <div className="flex items-center gap-4">
          {/* Network Status */}
          <div className="flex items-center gap-2">
            {isOffline ? (
              <>
                <Circle className="w-3 h-3 fill-amber-500 text-amber-500" />
                <span className="text-amber-400">Offline Mode</span>
              </>
            ) : isApiOnline ? (
              <>
                <Circle className="w-3 h-3 fill-med-accent-green text-med-accent-green" />
                <span className="text-gray-400">API Connected</span>
              </>
            ) : (
              <>
                <Circle className="w-3 h-3 fill-med-accent-red text-med-accent-red" />
                <span className="text-gray-400">API Disconnected</span>
              </>
            )}
          </div>
          
          {/* Connection icon */}
          <div className="flex items-center gap-2 text-gray-500">
            {!isOffline ? (
              <Wifi className="w-4 h-4" />
            ) : (
              <WifiOff className="w-4 h-4 text-amber-500" />
            )}
            <span>localhost:8000</span>
          </div>

          {/* PWA status */}
          {isRegistered && (
            <div className="flex items-center gap-2 text-gray-500">
              <Download className="w-4 h-4" />
              <span>PWA Ready</span>
            </div>
          )}
        </div>

        <div className="flex items-center gap-4">
          {/* Update available */}
          {isUpdateAvailable && (
            <button
              onClick={updateServiceWorker}
              className="flex items-center gap-2 text-med-accent-blue hover:text-blue-400 transition-colors"
            >
              <RefreshCw className="w-4 h-4" />
              <span>Update Available</span>
            </button>
          )}
          
          <div className="text-gray-500">
            DICOM Pipeline v1.0.0
          </div>
        </div>
      </div>
    </footer>
  )
}

