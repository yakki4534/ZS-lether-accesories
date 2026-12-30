/**
 * What sits beneath the header: the dark studio, the daylight end of the stage,
 * or ordinary page content, where the header needs its own background.
 */
export type Tone = 'dark' | 'light' | 'solid'
let tone: Tone = 'dark'
const listeners = new Set<() => void>()
export const getTone = () => tone
export function setTone(next: Tone) {
  if (next === tone) return
  tone = next
  listeners.forEach((l) => l())
}
export function onTone(l: () => void) {
  listeners.add(l)
  return () => void listeners.delete(l)
}
