import { useRef, useMemo } from 'react'
import { Canvas, useFrame } from '@react-three/fiber'
import { MeshDistortMaterial, Float, PerspectiveCamera } from '@react-three/drei'
import { EffectComposer, Bloom, Noise } from '@react-three/postprocessing'
import * as THREE from 'three'

function InfiniteGrid() {
  const gridRef = useRef<THREE.GridHelper>(null)
  useFrame((state) => {
    if (gridRef.current) {
      gridRef.current.position.z = (state.clock.elapsedTime * 2) % 2
    }
  })
  return (
    <group>
      <gridHelper ref={gridRef} args={[200, 100, '#6b21d9', '#4c1d95']} position={[0, -5, 0]} />
      <gridHelper args={[100, 50, '#8b5cf6', '#5b21b6']} position={[0, -4.9, 0]}
        // @ts-ignore
        material-opacity={0.3} material-transparent={true} />
    </group>
  )
}

function LiquidSphere() {
  const meshRef = useRef<THREE.Mesh>(null)
  useFrame((state) => {
    if (meshRef.current) {
      meshRef.current.rotation.x = Math.sin(state.clock.elapsedTime * 0.3) * 0.2
      meshRef.current.rotation.y = state.clock.elapsedTime * 0.2
    }
  })
  return (
    <Float speed={2} rotationIntensity={0.5} floatIntensity={0.5}>
      <mesh ref={meshRef} position={[0, 0, -5]} scale={3}>
        <icosahedronGeometry args={[1, 4]} />
        <MeshDistortMaterial color="#1a1a2e" emissive="#6b21d9" emissiveIntensity={0.2}
          roughness={0.1} metalness={0.9} distort={0.4} speed={2} />
      </mesh>
    </Float>
  )
}

function Particles() {
  const count = 500
  const positions = useMemo(() => {
    const pos = new Float32Array(count * 3)
    for (let i = 0; i < count; i++) {
      pos[i * 3] = (Math.random() - 0.5) * 100
      pos[i * 3 + 1] = (Math.random() - 0.5) * 100
      pos[i * 3 + 2] = (Math.random() - 0.5) * 100
    }
    return pos
  }, [])

  return (
    <points>
      <bufferGeometry>
        <bufferAttribute attach="attributes-position" count={count} array={positions} itemSize={3} />
      </bufferGeometry>
      <pointsMaterial size={0.15} color="#8b5cf6" transparent opacity={0.6} sizeAttenuation />
    </points>
  )
}

export default function LiquidBackground() {
  return (
    <div className="absolute inset-0 z-0">
      <Canvas dpr={[1, 2]} gl={{ antialias: true, alpha: false, powerPreference: 'high-performance' }}>
        <PerspectiveCamera makeDefault position={[0, 0, 15]} fov={60} />
        <ambientLight intensity={0.2} />
        <directionalLight position={[10, 10, 5]} intensity={0.5} />
        <pointLight position={[-10, -10, -5]} intensity={0.3} color="#8b5cf6" />
        <color attach="background" args={['#050510']} />
        <InfiniteGrid />
        <LiquidSphere />
        <Particles />
        <mesh position={[0, -3, -50]}>
          <sphereGeometry args={[5, 32, 32]} />
          <meshBasicMaterial color="#8b5cf6" transparent opacity={0.2} />
        </mesh>
        <EffectComposer>
          <Bloom intensity={0.5} luminanceThreshold={0.2} luminanceSmoothing={0.9} mipmapBlur />
          <Noise opacity={0.03} />
        </EffectComposer>
      </Canvas>
      <div className="absolute inset-0 pointer-events-none"
        style={{ background: 'linear-gradient(to bottom, rgba(0,0,0,0.3) 0%, transparent 30%, transparent 70%, rgba(0,0,0,0.5) 100%)' }} />
    </div>
  )
}
