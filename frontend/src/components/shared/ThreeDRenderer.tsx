import { useRef, Suspense } from 'react'
import { Canvas, useFrame } from '@react-three/fiber'
import { OrbitControls, PerspectiveCamera, Grid } from '@react-three/drei'
import { Maximize2, Layers } from 'lucide-react'
import clsx from 'clsx'
import * as THREE from 'three'

interface MeshData {
  vertices: number[][]
  faces: number[][]
  normals?: number[][]
  metadata?: Record<string, unknown>
}

interface ThreeDRendererProps {
  meshData?: MeshData
  className?: string
}

// Simple bone mesh component
function BoneMesh({ meshData }: { meshData: MeshData }) {
  const meshRef = useRef<THREE.Mesh>(null)
  
  // Animate rotation
  useFrame((state) => {
    if (meshRef.current) {
      meshRef.current.rotation.y = Math.sin(state.clock.elapsedTime * 0.3) * 0.2
    }
  })

  // Create geometry from mesh data
  const geometry = new THREE.BufferGeometry()
  
  if (meshData.vertices.length > 0) {
    const vertices = new Float32Array(meshData.vertices.flat())
    geometry.setAttribute('position', new THREE.BufferAttribute(vertices, 3))
    
    if (meshData.faces.length > 0) {
      const indices = new Uint32Array(meshData.faces.flat())
      geometry.setIndex(new THREE.BufferAttribute(indices, 1))
    }
    
    geometry.computeVertexNormals()
  }

  return (
    <mesh ref={meshRef} geometry={geometry} castShadow receiveShadow>
      <meshStandardMaterial
        color="#e0e0e0"
        metalness={0.1}
        roughness={0.8}
        side={THREE.DoubleSide}
      />
    </mesh>
  )
}

// Placeholder hip bone model for demo
function PlaceholderHipBone() {
  const groupRef = useRef<THREE.Group>(null)
  
  useFrame((state) => {
    if (groupRef.current) {
      groupRef.current.rotation.y = state.clock.elapsedTime * 0.2
    }
  })

  return (
    <group ref={groupRef}>
      {/* Simplified hip bone representation */}
      {/* Pelvis main body */}
      <mesh position={[0, 0, 0]} castShadow>
        <torusGeometry args={[2, 0.3, 16, 32, Math.PI]} />
        <meshStandardMaterial color="#f5f5dc" metalness={0.1} roughness={0.9} />
      </mesh>
      
      {/* Acetabulum (socket) - left */}
      <mesh position={[-1.5, -0.5, 0]} castShadow>
        <sphereGeometry args={[0.5, 16, 16, 0, Math.PI]} />
        <meshStandardMaterial color="#f0e68c" metalness={0.1} roughness={0.85} />
      </mesh>
      
      {/* Acetabulum (socket) - right */}
      <mesh position={[1.5, -0.5, 0]} castShadow>
        <sphereGeometry args={[0.5, 16, 16, 0, Math.PI]} />
        <meshStandardMaterial color="#f0e68c" metalness={0.1} roughness={0.85} />
      </mesh>
      
      {/* Ilium wings */}
      <mesh position={[-2.5, 1, 0]} rotation={[0, 0, -0.3]} castShadow>
        <boxGeometry args={[1, 2, 0.3]} />
        <meshStandardMaterial color="#f5f5dc" metalness={0.1} roughness={0.9} />
      </mesh>
      
      <mesh position={[2.5, 1, 0]} rotation={[0, 0, 0.3]} castShadow>
        <boxGeometry args={[1, 2, 0.3]} />
        <meshStandardMaterial color="#f5f5dc" metalness={0.1} roughness={0.9} />
      </mesh>
      
      {/* Ischium */}
      <mesh position={[-1, -1.2, 0]} castShadow>
        <cylinderGeometry args={[0.2, 0.3, 1]} />
        <meshStandardMaterial color="#f5f5dc" metalness={0.1} roughness={0.9} />
      </mesh>
      
      <mesh position={[1, -1.2, 0]} castShadow>
        <cylinderGeometry args={[0.2, 0.3, 1]} />
        <meshStandardMaterial color="#f5f5dc" metalness={0.1} roughness={0.9} />
      </mesh>
      
      {/* Measurement markers */}
      <mesh position={[-1.5, -0.5, 0.6]}>
        <sphereGeometry args={[0.1]} />
        <meshStandardMaterial color="#3b82f6" emissive="#3b82f6" emissiveIntensity={0.5} />
      </mesh>
      
      <mesh position={[1.5, -0.5, 0.6]}>
        <sphereGeometry args={[0.1]} />
        <meshStandardMaterial color="#10b981" emissive="#10b981" emissiveIntensity={0.5} />
      </mesh>
    </group>
  )
}

// Scene setup
function Scene({ meshData }: { meshData?: MeshData }) {
  return (
    <>
      <PerspectiveCamera makeDefault position={[0, 2, 8]} fov={50} />
      <OrbitControls
        enableDamping
        dampingFactor={0.05}
        minDistance={3}
        maxDistance={20}
      />
      
      {/* Lighting */}
      <ambientLight intensity={0.4} />
      <directionalLight
        position={[5, 10, 5]}
        intensity={0.8}
        castShadow
        shadow-mapSize={[1024, 1024]}
      />
      <directionalLight position={[-5, 5, -5]} intensity={0.4} />
      
      {/* Grid */}
      <Grid
        args={[20, 20]}
        cellSize={0.5}
        cellThickness={0.5}
        cellColor="#374151"
        sectionSize={2}
        sectionThickness={1}
        sectionColor="#4b5563"
        fadeDistance={30}
        fadeStrength={1}
        position={[0, -2, 0]}
      />
      
      {/* Render mesh or placeholder */}
      {meshData && meshData.vertices.length > 0 ? (
        <BoneMesh meshData={meshData} />
      ) : (
        <PlaceholderHipBone />
      )}
    </>
  )
}

export function ThreeDRenderer({ meshData, className }: ThreeDRendererProps) {
  const containerRef = useRef<HTMLDivElement>(null)

  const handleFullscreen = () => {
    if (!containerRef.current) return
    
    if (!document.fullscreenElement) {
      containerRef.current.requestFullscreen()
    } else {
      document.exitFullscreen()
    }
  }

  return (
    <div
      ref={containerRef}
      className={clsx('card overflow-hidden', className)}
    >
      <div className="flex items-center justify-between p-4 border-b border-gray-700">
        <div className="flex items-center gap-2">
          <Layers className="w-5 h-5 text-gray-400" />
          <h3 className="text-lg font-semibold text-white">3D Reconstruction</h3>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={handleFullscreen}
            className="p-2 rounded-lg bg-med-dark-700 hover:bg-med-dark-600 text-gray-300 hover:text-white transition-colors"
            title="Fullscreen"
          >
            <Maximize2 className="w-5 h-5" />
          </button>
        </div>
      </div>

      <div className="relative" style={{ height: '400px' }}>
        <Canvas shadows className="bg-med-dark-900">
          <Suspense fallback={null}>
            <Scene meshData={meshData} />
          </Suspense>
        </Canvas>

        {/* Controls hint */}
        <div className="absolute bottom-4 left-4 bg-med-dark-800/90 px-3 py-2 rounded-lg text-sm text-gray-400">
          <div>Left click + drag: Rotate</div>
          <div>Right click + drag: Pan</div>
          <div>Scroll: Zoom</div>
        </div>

        {/* Mesh info */}
        {meshData?.metadata && (
          <div className="absolute top-4 right-4 bg-med-dark-800/90 px-3 py-2 rounded-lg text-sm">
            <div className="text-gray-400">
              Vertices: <span className="text-white">{meshData.metadata.num_vertices as number}</span>
            </div>
            <div className="text-gray-400">
              Faces: <span className="text-white">{meshData.metadata.num_faces as number}</span>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

