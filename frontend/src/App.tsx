import { useState, useEffect } from 'react'
import { AnimatePresence } from 'framer-motion'
import LandingPage from './components/Landing/LandingPage'
import ChatWindow from './components/Chat/ChatWindow'
import { AppProvider } from './context/AppContext'
import './styles/globals.css'

function App() {
  const [showChat, setShowChat] = useState(false)
  const [isLoaded, setIsLoaded] = useState(false)

  useEffect(() => {
    const timer = setTimeout(() => setIsLoaded(true), 500)
    return () => clearTimeout(timer)
  }, [])

  return (
    <AppProvider>
      <div className="w-full h-full bg-black overflow-hidden">
        <AnimatePresence mode="wait">
          {!showChat ? (
            <LandingPage key="landing" onEnterChat={() => setShowChat(true)} isLoaded={isLoaded} />
          ) : (
            <ChatWindow key="chat" onBack={() => setShowChat(false)} />
          )}
        </AnimatePresence>
      </div>
    </AppProvider>
  )
}

export default App
