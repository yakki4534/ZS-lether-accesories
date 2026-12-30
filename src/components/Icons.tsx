/** The ZS mark, redrawn from the supplied logo image. Swap for the original vector when it is to hand. */
export function Mark({ className }: { className?: string }) {
  return (
    <svg className={className} viewBox="160 55 680 570" aria-hidden="true" focusable="false">
      <path className="mark-arc" d="M293 195A239 239 0 0 1 717 195A256 256 0 0 0 293 195ZM293 484A239 239 0 0 0 717 484A256 256 0 0 1 293 484Z" />
      <path fill="currentColor" fillRule="evenodd" d="M397 213H616A20 20 0 0 1 636 233V304H584A44.500 44.500 0 0 0 584 393H636V443A20 20 0 0 1 616 463H397A18 18 0 0 1 379 445V231A18 18 0 0 1 397 213ZM402 228V448H407V228ZM643 243C651 246 656 252 656 261V304H643ZM643 393H656V424C656 433 651 440 643 443ZM584 313H654V384H584A35.500 35.500 0 0 1 584 313Z" />
      <path fill="currentColor" d="M193 217L375 211L227 454H288C325 453 348 438 365 400L368 401L355 464L178 466L322 225.5L262 226C225 227 203 240 190 281L186.5 280ZM807 284V219C792 223 784 222 775 219C762 213 749 210.5 735 210.5C690 210.5 666 240 666 277C666 320 700 337 735 357C768 377 786 392 786 415C786 445 764 459 738 459C700 459 676 435 667 392H663V466C672 459 681 458 692 461C707 466 721 468 738 468C792 468 821 440 821 400C821 358 790 338 757 319C722 299 698 287 698 258C698 232 714 219 738 219C772 219 795 243 803 284Z" />
    </svg>
  )
}

const line = { fill: 'none', stroke: 'currentColor', strokeWidth: 1.5, strokeLinecap: 'square' as const }

export const Arrow = ({ back = false }: { back?: boolean }) => (
  <svg className="icon" viewBox="0 0 20 12" width="20" height="12" aria-hidden="true" focusable="false">
    <path {...line} d={back ? 'M19 6H2M7 1L2 6l5 5' : 'M1 6h17M13 1l5 5-5 5'} />
  </svg>
)
export const Close = () => (
  <svg className="icon" viewBox="0 0 16 16" width="16" height="16" aria-hidden="true" focusable="false">
    <path {...line} d="M2 2l12 12M14 2L2 14" />
  </svg>
)
export const Minus = () => (
  <svg className="icon" viewBox="0 0 12 12" width="12" height="12" aria-hidden="true" focusable="false">
    <path {...line} d="M1 6h10" />
  </svg>
)
export const Plus = () => (
  <svg className="icon" viewBox="0 0 12 12" width="12" height="12" aria-hidden="true" focusable="false">
    <path {...line} d="M1 6h10M6 1v10" />
  </svg>
)
/** Look closer, or step back. */
export const Loupe = ({ out = false }: { out?: boolean }) => (
  <svg className="icon" viewBox="0 0 18 18" width="18" height="18" aria-hidden="true" focusable="false">
    <path {...line} d={`M13 7.500a5.500 5.500 0 1 1 -11 0a5.500 5.500 0 0 1 11 0M11.600 11.600L16.500 16.500M5 7.500h5${out ? '' : 'M7.500 5v5'}`} />
  </svg>
)
