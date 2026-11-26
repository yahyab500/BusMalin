const CELL = 40

const center = ([x, y], offset = 0) => [x * CELL + CELL / 2 + offset, y * CELL + CELL / 2 + offset]
const toPoints = (cells, offset) => cells.map((c) => center(c, offset).join(',')).join(' ')

/** Position interpolée du bus le long des cases, pour t compris entre 0 et cells.length - 1. */
function busPosition(cells, t) {
  const i = Math.min(Math.floor(t), cells.length - 1)
  const j = Math.min(i + 1, cells.length - 1)
  const f = t - i
  const [x1, y1] = center(cells[i])
  const [x2, y2] = center(cells[j])
  return [x1 + (x2 - x1) * f, y1 + (y2 - y1) * f]
}

function Building({ x, y }) {
  const px = x * CELL
  const py = y * CELL
  return (
    <g>
      <rect x={px + 3} y={py + 3} width={CELL - 6} height={CELL - 6} rx={5} fill="var(--color-navy)" />
      <rect x={px + 10} y={py + 10} width={7} height={7} rx={1} fill="var(--color-navy-soft)" />
      <rect x={px + 23} y={py + 10} width={7} height={7} rx={1} fill="var(--color-navy-soft)" />
      <rect x={px + 10} y={py + 23} width={7} height={7} rx={1} fill="var(--color-navy-soft)" />
      <rect x={px + 23} y={py + 23} width={7} height={7} rx={1} fill="var(--color-navy-soft)" />
    </g>
  )
}

function Bus({ x, y }) {
  return (
    <g transform={`translate(${x - 16} ${y - 13})`} aria-hidden="true">
      <rect x="0" y="2" width="32" height="20" rx="5" fill="var(--color-bus)" stroke="#8A5F00" strokeWidth="1.5" />
      <rect x="4" y="6" width="7" height="6" rx="1" fill="var(--color-navy)" />
      <rect x="13" y="6" width="7" height="6" rx="1" fill="var(--color-navy)" />
      <rect x="22" y="6" width="6" height="6" rx="1" fill="var(--color-navy)" />
      <circle cx="8" cy="23" r="3.5" fill="var(--color-navy)" />
      <circle cx="24" cy="23" r="3.5" fill="var(--color-navy)" />
    </g>
  )
}

/**
 * Grille du quartier en SVG.
 * routes : [{ key, cells, color, dashed }] — le premier trajet est celui que suit le bus.
 * t : position du bus (indice de case, décimal) ou null si pas d'animation.
 * Mode Défi : onStudentClick(id) rend les maisons cliquables, done = élèves déjà récupérés,
 * busCell = case [x, y] où le bus est arrêté.
 */
export default function Grid({ scenario, routes = [], ranks, arrivals = {}, t = null, onStudentClick, done, busCell }) {
  const { size, obstacles, school, students } = scenario
  const px = size * CELL
  const main = routes[0]
  const animating = t !== null && main
  const bus = animating ? busPosition(main.cells, t) : busCell ? center(busCell) : null

  return (
    <svg
      viewBox={`0 0 ${px} ${px}`}
      className="h-auto w-full rounded-xl border border-slate-200 bg-white"
      role="img"
      aria-label={`Quartier de ${size} cases sur ${size}, une école et ${students.length} maisons d'élèves`}
    >
      <defs>
        <pattern id="cell" width={CELL} height={CELL} patternUnits="userSpaceOnUse">
          <rect width={CELL} height={CELL} fill="var(--color-road)" />
          <path d={`M ${CELL} 0 L 0 0 0 ${CELL}`} fill="none" stroke="#FFFFFF" strokeWidth="2" />
        </pattern>
      </defs>
      <rect width={px} height={px} fill="url(#cell)" />

      {obstacles.map(([x, y]) => <Building key={`${x}-${y}`} x={x} y={y} />)}

      {/* Trajets : le second est décalé pour rester visible quand ils se superposent */}
      {routes.map((r, i) => {
        const offset = i === 0 ? 0 : 6
        return (
          <polyline
            key={r.key}
            points={toPoints(r.cells, offset)}
            fill="none"
            stroke={r.color}
            strokeWidth={i === 0 ? 6 : 4}
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeDasharray={r.dashed ? '10 8' : undefined}
            opacity={animating && i === 0 ? 0.25 : 0.9}
          />
        )
      })}
      {animating && (
        <polyline
          points={[...main.cells.slice(0, Math.floor(t) + 1).map((c) => center(c).join(',')), bus.join(',')].join(' ')}
          fill="none"
          stroke={main.color}
          strokeWidth={6}
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      )}

      {/* École */}
      <g>
        <rect x={school.x * CELL + 3} y={school.y * CELL + 3} width={CELL - 6} height={CELL - 6} rx={6}
          fill="var(--color-bus)" stroke="#8A5F00" strokeWidth="2" />
        <text x={school.x * CELL + CELL / 2} y={school.y * CELL + CELL / 2 + 5} textAnchor="middle"
          fontSize="15" fontWeight="700" fill="var(--color-navy)">É</text>
      </g>

      {/* Maisons des élèves */}
      {students.map((s) => {
        const [cx, cy] = center([s.x, s.y])
        const picked = (animating && arrivals[s.id] !== undefined && t >= arrivals[s.id]) || done?.has(s.id)
        const rank = ranks?.[s.id]
        const clickable = onStudentClick && !done?.has(s.id)
        const interactive = clickable
          ? {
              role: 'button',
              tabIndex: 0,
              'aria-label': `Aller chercher l'élève ${s.id}`,
              onClick: () => onStudentClick(s.id),
              onKeyDown: (e) => {
                if (e.key === 'Enter' || e.key === ' ') {
                  e.preventDefault()
                  onStudentClick(s.id)
                }
              },
              // Survol et focus clavier visibles sur le cercle de la maison (le 1er cercle est la zone de clic)
              className: 'cursor-pointer outline-none [&:hover>circle:nth-of-type(2)]:fill-bus-soft [&:focus-visible>circle:nth-of-type(2)]:[stroke-width:5] [&:focus-visible>circle:nth-of-type(2)]:[stroke:var(--color-player)]',
            }
          : {}
        return (
          <g key={s.id} {...interactive}>
            {clickable && <circle cx={cx} cy={cy} r={CELL / 2} fill="transparent" />}
            <circle cx={cx} cy={cy} r={13} fill={picked ? '#D1FAE5' : '#FFFFFF'}
              stroke={picked ? 'var(--color-route-a)' : 'var(--color-navy)'} strokeWidth="2.5" />
            <text x={cx} y={cy + 4.5} textAnchor="middle" fontSize="13" fontWeight="700" fill="var(--color-navy)">
              {s.id}
            </text>
            {rank && (
              <g>
                <circle cx={cx + 13} cy={cy - 13} r={8} fill="var(--color-bus)" stroke="#FFFFFF" strokeWidth="1.5" />
                <text x={cx + 13} y={cy - 9.5} textAnchor="middle" fontSize="10" fontWeight="700" fill="var(--color-navy)">
                  {rank}
                </text>
              </g>
            )}
          </g>
        )
      })}

      {bus && <Bus x={bus[0]} y={bus[1]} />}
    </svg>
  )
}
