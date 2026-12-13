/* eslint-disable react-refresh/only-export-components */
import { createContext, useCallback, useContext, useState } from 'react'
import { CircleCheck, CircleX, X } from 'lucide-react'

const ToastContext = createContext(() => {})

export function ToastProvider({ children }) {
  const [toast, setToast] = useState(null)
  const notify = useCallback((message, type = 'success') => {
    setToast({ message, type, id: Date.now() })
    window.setTimeout(() => setToast(null), 4200)
  }, [])
  return (
    <ToastContext.Provider value={notify}>
      {children}
      {toast && <div className={`toast toast-${toast.type}`} role="status">
        {toast.type === 'error' ? <CircleX size={18} /> : <CircleCheck size={18} />}
        <span>{toast.message}</span>
        <button className="icon-button" onClick={() => setToast(null)} aria-label="Dismiss notification"><X size={16} /></button>
      </div>}
    </ToastContext.Provider>
  )
}

export function useToast() {
  return useContext(ToastContext)
}
