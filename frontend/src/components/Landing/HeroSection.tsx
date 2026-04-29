import { motion } from 'framer-motion'
import GlassButton from './GlassButton'
import { FiExternalLink, FiMessageCircle } from 'react-icons/fi'

interface HeroSectionProps {
  onEnterChat: () => void
  isLoaded: boolean
}

export default function HeroSection({ onEnterChat, isLoaded }: HeroSectionProps) {
  return (
    <div className="max-w-4xl mx-auto text-center px-4">
      <motion.div
        initial={{ opacity: 0, y: -10 }}
        animate={{ opacity: isLoaded ? 1 : 0, y: isLoaded ? 0 : -10 }}
        transition={{ duration: 0.6, delay: 0.1 }}
        className="inline-block mb-4 px-4 py-1.5 rounded-full glass text-sm text-violet-300 font-medium"
      >
        AI-Powered Knowledge Gateway
      </motion.div>

      <motion.h1
        initial={{ opacity: 0, y: 30 }}
        animate={{ opacity: isLoaded ? 1 : 0, y: isLoaded ? 0 : 30 }}
        transition={{ duration: 0.8, delay: 0.2 }}
        className="text-4xl sm:text-5xl md:text-7xl font-bold text-white mb-4 tracking-tight leading-tight"
      >
        Academy of Technology
        <span className="block text-violet-400 neon-text">Intelligence Center</span>
      </motion.h1>

      <motion.p
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: isLoaded ? 1 : 0, y: isLoaded ? 0 : 20 }}
        transition={{ duration: 0.8, delay: 0.4 }}
        className="text-lg md:text-xl text-white/60 mb-12 max-w-2xl mx-auto font-light"
      >
        Your intelligent companion for everything AOT. Ask about admissions, placements,
        academics, faculty, and more.
      </motion.p>

      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: isLoaded ? 1 : 0, y: isLoaded ? 0 : 20 }}
        transition={{ duration: 0.8, delay: 0.6 }}
        className="flex flex-col sm:flex-row items-center justify-center gap-4"
      >
        <GlassButton variant="outline" size="lg"
          onClick={() => window.open('https://aot.edu.in/', '_blank')} className="group">
          <span className="flex items-center gap-2">
            Explore Website
            <FiExternalLink className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
          </span>
        </GlassButton>

        <GlassButton variant="primary" size="lg" onClick={onEnterChat}
          className="group neon-glow">
          <span className="flex items-center gap-2">
            Start Assistant
            <FiMessageCircle className="w-4 h-4 group-hover:scale-110 transition-transform" />
          </span>
        </GlassButton>
      </motion.div>

      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: isLoaded ? 0.4 : 0 }}
        transition={{ duration: 0.8, delay: 1 }}
        className="mt-16 text-sm text-white/30"
      >
        Powered by Llama 3.1 8B • Free & Unlimited • Runs Locally
      </motion.div>
    </div>
  )
}
