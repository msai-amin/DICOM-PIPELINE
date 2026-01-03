import axios from 'axios'
import type { MeasurementResult, HealthStatus, ModelVersion, EvaluationResult, TestRun } from '../types'

const API_BASE = '/api/v1'

const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Health Check
export async function checkHealth(): Promise<HealthStatus> {
  const response = await api.get('/health')
  return response.data
}

// Pipeline Endpoints
export async function analyzeDicom(dicomPath: string, mockMode = true): Promise<MeasurementResult> {
  const response = await api.post('/analyze', {
    dicom_path: dicomPath,
    mock_mode: mockMode,
  })
  return response.data
}

export async function validateDicom(dicomPath: string): Promise<{
  status: string
  pixel_spacing: [number, number]
  image_shape: number[]
}> {
  const response = await api.post('/validate', {
    dicom_path: dicomPath,
  })
  return response.data
}

export async function processDicom(dicomPath: string, mockMode = true): Promise<MeasurementResult> {
  const response = await api.post('/process', {
    dicom_path: dicomPath,
    mock_mode: mockMode,
  })
  return response.data
}

// MLOps Endpoints
export async function listModels(): Promise<ModelVersion[]> {
  const response = await api.get('/models')
  return response.data
}

export async function uploadModel(file: File, metadata: Partial<ModelVersion>): Promise<ModelVersion> {
  const formData = new FormData()
  formData.append('file', file)
  formData.append('metadata', JSON.stringify(metadata))
  
  const response = await api.post('/models/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return response.data
}

export async function activateModel(modelId: string): Promise<ModelVersion> {
  const response = await api.post(`/models/${modelId}/activate`)
  return response.data
}

export async function getModelMetrics(modelId: string): Promise<EvaluationResult> {
  const response = await api.get(`/metrics/${modelId}`)
  return response.data
}

export async function runEvaluation(modelId: string, datasetPath: string): Promise<TestRun> {
  const response = await api.post('/evaluate', {
    model_id: modelId,
    dataset_path: datasetPath,
  })
  return response.data
}

export async function getTestRunStatus(runId: string): Promise<TestRun> {
  const response = await api.get(`/test-runs/${runId}`)
  return response.data
}

// File listing (for DICOM browser)
export async function listDicomFiles(directory: string): Promise<string[]> {
  const response = await api.get('/files', { params: { directory } })
  return response.data
}

// Get DICOM image as data URL
export function getDicomImageUrl(dicomPath: string): string {
  // Use query parameter instead of path parameter
  const encodedPath = encodeURIComponent(dicomPath)
  return `${API_BASE}/dicom-image?dicom_path=${encodedPath}`
}

