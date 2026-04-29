import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App'

const root = document.getElementById('root')!
const loadingScreen = root.querySelector('.loading-screen')
if (loadingScreen) loadingScreen.remove()

ReactDOM.createRoot(root).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)
