import { motion } from 'framer-motion'
import LiquidBackground from './LiquidBackground'
import HeroSection from './HeroSection'

interface LandingPageProps {
  onEnterChat: () => void
  isLoaded: boolean
}

export default function LandingPage({ onEnterChat, isLoaded }: LandingPageProps) {
  return (
    <motion.div
      className="relative w-full h-full"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      transition={{ duration: 0.5 }}
    >
      <LiquidBackground />
      <div className="absolute inset-0 z-10 flex flex-col items-center justify-center px-4">
        <HeroSection onEnterChat={onEnterChat} isLoaded={isLoaded} />
      </div>
    </motion.div>
  )
}
