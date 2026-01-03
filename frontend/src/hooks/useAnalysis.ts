import { useMutation, useQuery } from '@tanstack/react-query'
import { analyzeDicom, validateDicom, checkHealth } from '../services/api'
import { useStore } from './useStore'

export function useHealthCheck() {
  return useQuery({
    queryKey: ['health'],
    queryFn: checkHealth,
    refetchInterval: 30000, // Check every 30 seconds
  })
}

export function useValidateDicom() {
  return useMutation({
    mutationFn: (dicomPath: string) => validateDicom(dicomPath),
  })
}

export function useAnalyzeDicom() {
  const setCurrentResult = useStore((state) => state.setCurrentResult)
  const setIsLoading = useStore((state) => state.setIsLoading)

  return useMutation({
    mutationFn: ({ dicomPath, mockMode = true }: { dicomPath: string; mockMode?: boolean }) =>
      analyzeDicom(dicomPath, mockMode),
    onMutate: () => {
      setIsLoading(true)
    },
    onSuccess: (data) => {
      setCurrentResult(data)
      setIsLoading(false)
    },
    onError: () => {
      setIsLoading(false)
    },
  })
}

