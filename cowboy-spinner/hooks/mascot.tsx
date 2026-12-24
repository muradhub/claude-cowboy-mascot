import type { ClientSurface } from 'claude-code'

import { ANIMATIONS, COLUMNS, FRAMES, ROWS } from './frames'
import type { Run } from './frames'
import { BURST_AT, compose, burst, DONE_AT, fly, HOP_AT, petArt } from './pet'
import type { Spark } from './pet'

// Seconds at rest between two animations, picked at random.
const REST_MIN = 30
const REST_MAX = 60
const TICK_MS = 50
// Holding the button keeps him purring for this long at most.
const HOLD_MAX_MS = 6000

// `pets` counts the /pet commands so far; the region is `columns` by `rows`.
type Props = { pets: number; columns: number; rows: number }

// One per instance, changed in place; `show` draws what it holds.
type Scene = {
  art: Run[][]
  sparks: Spark[]
  // Clears whichever timer is running: rest, animation or petting.
  stop: () => void
  last: number
  seenPets: number
  columns: number
  rows: number
  isPetting: boolean
  time: number
  // Milliseconds of holding left; 0 when the button is up.
  hold: number
  combo: number
}
type State = { scene: Scene }
type Surface = ClientSurface<State>

const show = (surface: Surface, scene: Scene) => surface.setState({ scene })

function rest(surface: Surface, scene: Scene) {
  let seconds = REST_MIN + Math.floor(Math.random() * (REST_MAX - REST_MIN + 1))
  scene.stop = surface.every(1000, () => {
    seconds -= 1
    if (seconds > 0 || surface.isMotionReduced) return
    scene.stop()
    // Any but the last one played.
    play(surface, scene, (scene.last + 1 + Math.floor(Math.random() * (ANIMATIONS.length - 1))) % ANIMATIONS.length)
  })
}

function play(surface: Surface, scene: Scene, index: number) {
  const steps = ANIMATIONS[index]?.[1] ?? []
  let step = 0
  let left = steps[0]?.[1] ?? 0
  scene.last = index
  scene.art = FRAMES[steps[0]?.[0] ?? 0] ?? []
  show(surface, scene)

  scene.stop = surface.every(TICK_MS, () => {
    left -= TICK_MS
    if (left > 0) return
    step += 1
    const next = steps[step]
    scene.art = FRAMES[next?.[0] ?? 0] ?? []
    show(surface, scene)
    if (next) {
      left += next[1]
    } else {
      scene.stop()
      rest(surface, scene)
    }
  })
}

// Stars from the top of his head.
function sparkle(surface: Surface, scene: Scene, count: number, power: number) {
  if (surface.isMotionReduced) return
  const x = scene.columns - COLUMNS + 6
  const y = scene.rows - ROWS + 1
  scene.sparks = [...scene.sparks, ...burst(x, y, count, power)].slice(-120)
}

// Purr with small sparkles, crouch, then hop in a big burst. Another pet on the
// way starts the purr again and makes the burst bigger.
function pet(surface: Surface, scene: Scene) {
  scene.combo = scene.isPetting ? Math.min(scene.combo + 1, 6) : 0
  scene.time = 0
  scene.art = petArt(0)
  sparkle(surface, scene, 6, 0.3)
  show(surface, scene)
  if (scene.isPetting) return

  scene.isPetting = true
  scene.stop()
  scene.stop = surface.every(TICK_MS, () => {
    scene.time += TICK_MS
    scene.hold = Math.max(0, scene.hold - TICK_MS)
    if (scene.hold > 0 && scene.time >= HOP_AT) scene.time = 0
    if (scene.time < HOP_AT && scene.time % 150 === 0) sparkle(surface, scene, 1, 0.3)
    if (scene.time === BURST_AT) sparkle(surface, scene, 26 + 8 * scene.combo, 0.48 + 0.03 * scene.combo)
    scene.sparks = fly(scene.sparks)
    // Reduced motion: his happy face alone.
    scene.art = petArt(surface.isMotionReduced ? DONE_AT : scene.time)
    if (scene.time >= DONE_AT && scene.sparks.length === 0) {
      scene.stop()
      scene.isPetting = false
      scene.art = FRAMES[0] ?? []
      rest(surface, scene)
    }
    show(surface, scene)
  })
}

function start(props: Props, surface: Surface): Scene {
  const scene: Scene = {
    art: FRAMES[0] ?? [],
    sparks: [],
    stop: () => {},
    last: Math.floor(Math.random() * ANIMATIONS.length),
    seenPets: props.pets,
    columns: props.columns,
    rows: props.rows,
    isPetting: false,
    time: 0,
    hold: 0,
    combo: 0,
  }
  surface.onPointer(e => {
    if (e.type === 'up') scene.hold = 0
    if (e.type !== 'down' || e.button !== 'left') return
    // His body, and the row he hops into; never the empty cells around him.
    const x = e.x - (scene.columns - COLUMNS)
    const y = e.y - (scene.rows - ROWS)
    if (x < 2 || x > 10 || y < 1 || y >= ROWS) return
    scene.hold = HOLD_MAX_MS
    pet(surface, scene)
  })
  rest(surface, scene)
  show(surface, scene)
  return scene
}

export default function Mascot(props: Props, surface: Surface) {
  const { Box, Text } = surface.elements
  const scene = surface.state?.scene ?? start(props, surface)

  scene.columns = props.columns
  scene.rows = props.rows
  if (props.pets !== scene.seenPets) {
    // A reload of the mod counts from 0 again: that is no pet.
    const isPet = props.pets > scene.seenPets
    scene.seenPets = props.pets
    if (isPet) pet(surface, scene)
  }

  // Blank cells are empty Boxes, not spaces, so the transcript shows through.
  return (
    <Box flexDirection="column" width={props.columns} height={props.rows}>
      {compose(scene.art, scene.sparks, props.columns, props.rows, COLUMNS).map(row => (
        <Box flexDirection="row" height={1}>
          {row.map(([text, color, backgroundColor]) =>
            color ? <Text color={color} backgroundColor={backgroundColor}>{text}</Text> : <Box width={text.length} flexShrink={0} />,
          )}
        </Box>
      ))}
    </Box>
  )
}
