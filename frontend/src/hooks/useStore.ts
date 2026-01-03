import { create } from 'zustand'
import type { AppState } from '../types'

export const useStore = create<AppState>((set) => ({
  selectedDicomPath: null,
  setSelectedDicomPath: (path) => set({ selectedDicomPath: path }),
  currentResult: null,
  setCurrentResult: (result) => set({ currentResult: result }),
  isLoading: false,
  setIsLoading: (loading) => set({ isLoading: loading }),
}))

