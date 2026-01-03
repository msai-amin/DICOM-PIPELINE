import { ReactNode } from 'react'
import { Navigation } from './Navigation'
import { StatusBar } from './StatusBar'

interface LayoutProps {
  children: ReactNode
}

export function Layout({ children }: LayoutProps) {
  return (
    <div className="min-h-screen bg-med-dark-900 flex flex-col">
      <Navigation />
      <main className="flex-1 container mx-auto px-4 py-6">
        {children}
      </main>
      <StatusBar />
    </div>
  )
}

