// Measurement Result from API
export interface LandmarkPoint {
  x: number
  y: number
  confidence: number
  label: string
  x_mm: number
  y_mm: number
}

export interface MeasurementResult {
  dice_score: number
  confidence: number
  physical_measurements: Record<string, number>
  landmarks: LandmarkPoint[]
  timestamp: string
  dicom_metadata: Record<string, unknown>
  processing_info: {
    request_id: string
    mock_mode: boolean
    pixel_spacing: [number, number]
  }
}

// Model Management
export interface ModelVersion {
  id: string
  name: string
  version: string
  created_at: string
  is_active: boolean
  metrics: ModelMetrics
  description?: string
}

export interface ModelMetrics {
  dice_score: number
  iou: number
  accuracy: number
  inference_time_ms: number
}

// Evaluation
export interface EvaluationResult {
  model_id: string
  dataset_name: string
  metrics: ModelMetrics
  samples_evaluated: number
  failed_samples: number
  created_at: string
}

// Test Run
export interface TestRun {
  id: string
  model_id: string
  status: 'pending' | 'running' | 'completed' | 'failed'
  progress: number
  total_samples: number
  completed_samples: number
  started_at: string
  completed_at?: string
  results?: EvaluationResult
}

// API Response Types
export interface ApiResponse<T> {
  data: T
  status: 'success' | 'error'
  message?: string
}

export interface HealthStatus {
  status: string
  service: string
}

// Store Types
export interface AppState {
  selectedDicomPath: string | null
  setSelectedDicomPath: (path: string | null) => void
  currentResult: MeasurementResult | null
  setCurrentResult: (result: MeasurementResult | null) => void
  isLoading: boolean
  setIsLoading: (loading: boolean) => void
}

