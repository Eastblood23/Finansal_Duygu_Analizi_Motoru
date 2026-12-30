import { useEffect, useRef } from 'react';

// Escape tuşuna basılınca kapat.
export function useEscapeKey(onEscape, enabled = true) {
  const handler = useRef(onEscape);
  handler.current = onEscape;
  useEffect(() => {
    if (!enabled) return undefined;
    const onKeyDown = (event) => {
      if (event.key === 'Escape') handler.current();
    };
    document.addEventListener('keydown', onKeyDown);
    return () => document.removeEventListener('keydown', onKeyDown);
  }, [enabled]);
}

// Verilen kutunun dışına basılınca (fare veya dokunma) kapat.
export function useOutsidePress(ref, onOutside, enabled = true) {
  const handler = useRef(onOutside);
  handler.current = onOutside;
  useEffect(() => {
    if (!enabled) return undefined;
    const onPointerDown = (event) => {
      if (ref.current && !ref.current.contains(event.target)) handler.current();
    };
    document.addEventListener('pointerdown', onPointerDown);
    return () => document.removeEventListener('pointerdown', onPointerDown);
  }, [ref, enabled]);
}

// Modal arka planı için: yalnızca doğrudan boş alana basılırsa kapat.
// Kutunun içinde başlayıp dışarıda biten bir sürükleme (ör. metin seçimi) kapatmaz.
export const overlayDismiss = (onClose, disabled = false) => ({
  onMouseDown: (event) => {
    if (!disabled && event.target === event.currentTarget) onClose();
  },
});
