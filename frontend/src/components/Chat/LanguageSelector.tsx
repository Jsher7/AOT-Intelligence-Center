import { clsx } from 'clsx'
import { useAppState, type Lang } from '../../context/AppContext'

const OPTIONS: { code: Lang; label: string; aria: string }[] = [
  { code: 'en', label: 'EN', aria: 'English' },
  { code: 'hi', label: 'हि', aria: 'Hindi' },
  { code: 'bn', label: 'বা', aria: 'Bengali' },
]

export default function LanguageSelector() {
  const { language, setLanguage } = useAppState()
  return (
    <div
      role="radiogroup"
      aria-label="Language"
      className="flex items-center gap-1 rounded-xl border border-white/20 bg-white/5 backdrop-blur-xl p-1"
    >
      {OPTIONS.map(opt => {
        const active = language === opt.code
        return (
          <button
            key={opt.code}
            role="radio"
            aria-checked={active}
            aria-label={opt.aria}
            title={opt.aria}
            onClick={() => setLanguage(opt.code)}
            className={clsx(
              'px-2.5 py-1 text-xs font-semibold rounded-lg transition-all duration-200 active:scale-95',
              active
                ? 'bg-white/25 border border-white/40 text-white shadow-[0_0_10px_rgba(255,255,255,0.15)]'
                : 'text-white/60 hover:text-white hover:bg-white/10 border border-transparent',
            )}
          >
            {opt.label}
          </button>
        )
      })}
    </div>
  )
}
